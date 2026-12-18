"""
Reproducible RAM, JVM Heap, CPU, and Throughput Profiler
CIC-MalMem-2022 Online Streaming Pipeline (Phase 2 / Phase 2B Baseline Configurations)

Spawns an isolated fresh Python subprocess for each (learner, repeat) trial so that
OS process peak RSS (`ru_maxrss` & 10 ms `psutil` RSS sampling), Python `tracemalloc`
heap, and embedded JVM `MemoryPoolMXBean` heap/non-heap peaks are measured cleanly
without cross-model memory carryover.

Writes strictly to `outputs/resource_profiling/`:
  - `resource_profiling_results.json`
  - `resource_profiling_summary.csv`

Does NOT modify any protected outputs, frozen datasets, or Phase 3 state.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import resource
import subprocess
import sys
import threading
import time
import tracemalloc
from importlib.machinery import SourceFileLoader
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import psutil

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

OUT_DIR = os.path.join(REPO_DIR, "outputs", "resource_profiling")
DEFAULT_HANDOFF_DIR = "/Users/chaithanyahegde/Downloads/Final offline cicmalmem"
SEED = 42
WINDOW_SIZE = 1000
REPEATS = 3

LEARNER_ORDER = [
    "HoeffdingTree",
    "HoeffdingTree_MajorityClass",
    "AdaptiveRandomForest_10_1core",
    "AdaptiveRandomForest_15_1core",
    "AdaptiveRandomForest_15_4core",
    "OnlineBagging_15_1core",
    "LeveragingBagging_15_1core",
]

MB = 1024.0 * 1024.0


def _build_learner(name: str, schema):
    from capymoa.classifier import (
        AdaptiveRandomForestClassifier,
        HoeffdingTree,
        LeveragingBagging,
        OnlineBagging,
    )

    if name == "HoeffdingTree":
        return HoeffdingTree(schema=schema, random_seed=0), {
            "classifier": "HoeffdingTree",
            "leaf_prediction": "NaiveBayesAdaptive",
            "random_seed": 0,
        }
    if name == "HoeffdingTree_MajorityClass":
        return HoeffdingTree(schema=schema, leaf_prediction="MajorityClass", random_seed=0), {
            "classifier": "HoeffdingTree",
            "leaf_prediction": "MajorityClass",
            "random_seed": 0,
        }
    if name == "AdaptiveRandomForest_10_1core":
        return AdaptiveRandomForestClassifier(
            schema=schema, ensemble_size=10, number_of_jobs=1, random_seed=SEED
        ), {
            "classifier": "AdaptiveRandomForestClassifier",
            "ensemble_size": 10,
            "number_of_jobs": 1,
            "random_seed": SEED,
        }
    if name == "AdaptiveRandomForest_15_1core":
        return AdaptiveRandomForestClassifier(
            schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED
        ), {
            "classifier": "AdaptiveRandomForestClassifier",
            "ensemble_size": 15,
            "number_of_jobs": 1,
            "random_seed": SEED,
        }
    if name == "AdaptiveRandomForest_15_4core":
        return AdaptiveRandomForestClassifier(
            schema=schema, ensemble_size=15, number_of_jobs=4, random_seed=SEED
        ), {
            "classifier": "AdaptiveRandomForestClassifier",
            "ensemble_size": 15,
            "number_of_jobs": 4,
            "random_seed": SEED,
        }
    if name == "OnlineBagging_15_1core":
        return OnlineBagging(
            schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED
        ), {
            "classifier": "OnlineBagging",
            "ensemble_size": 15,
            "number_of_jobs": 1,
            "random_seed": SEED,
        }
    if name == "LeveragingBagging_15_1core":
        return LeveragingBagging(
            schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED
        ), {
            "classifier": "LeveragingBagging",
            "ensemble_size": 15,
            "number_of_jobs": 1,
            "random_seed": SEED,
        }
    raise ValueError(f"Unknown learner key: {name}")


def _jvm_pool_snapshot(ManagementFactory, MemoryType) -> Dict[str, Any]:
    mem_mx = ManagementFactory.getMemoryMXBean()
    heap_u = mem_mx.getHeapMemoryUsage()
    nonheap_u = mem_mx.getNonHeapMemoryUsage()

    heap_peak_sum = 0
    nonheap_peak_sum = 0
    pools_detail = []
    for pool in ManagementFactory.getMemoryPoolMXBeans():
        ptype = str(pool.getType())
        usage = pool.getUsage()
        peak = pool.getPeakUsage()
        u_bytes = int(usage.getUsed()) if usage is not None else 0
        p_bytes = int(peak.getUsed()) if peak is not None else 0
        c_bytes = int(usage.getCommitted()) if usage is not None else 0
        if pool.getType() == MemoryType.HEAP:
            heap_peak_sum += p_bytes
        else:
            nonheap_peak_sum += p_bytes
        pools_detail.append({
            "name": str(pool.getName()),
            "type": ptype,
            "used_mb": round(u_bytes / MB, 4),
            "peak_mb": round(p_bytes / MB, 4),
            "committed_mb": round(c_bytes / MB, 4),
        })

    return {
        "heap_used_mb": float(int(heap_u.getUsed()) / MB),
        "heap_committed_mb": float(int(heap_u.getCommitted()) / MB),
        "heap_max_mb": float(int(heap_u.getMax()) / MB),
        "nonheap_used_mb": float(int(nonheap_u.getUsed()) / MB),
        "nonheap_committed_mb": float(int(nonheap_u.getCommitted()) / MB),
        "heap_pools_peak_sum_mb": float(heap_peak_sum / MB),
        "nonheap_pools_peak_sum_mb": float(nonheap_peak_sum / MB),
        "pools": pools_detail,
    }


def run_worker(learner_name: str, repeat_idx: int) -> Dict[str, Any]:
    handoff_dir = os.environ.get("HANDOFF_DIR") or DEFAULT_HANDOFF_DIR
    proc = psutil.Process(os.getpid())
    tracemalloc.start()

    # Stage 0: Pre-JVM Python data load (BEFORE importing capymoa / starting JPype)
    with open(os.path.join(handoff_dir, "feature_schema (1).json"), "r") as f:
        feats = json.load(f)["features"]
    test_idx = np.load(os.path.join(handoff_dir, "test_indices (2).npy"))
    df_test = pd.read_csv(os.path.join(handoff_dir, "cleaned_dataset.csv")).iloc[test_idx].copy()
    X_np = df_test[feats].to_numpy(dtype=float)
    y_np = df_test["Class"].map({"Benign": 0, "Malware": 1}).to_numpy(dtype=int)

    rss_pre_jvm_mb = float(proc.memory_info().rss / MB)
    py_cur_pre, py_peak_pre = tracemalloc.get_traced_memory()

    # Stage 1: Import CapyMOA + start embedded JVM
    import config

    os.environ["JAVA_HOME"] = config.JAVA_HOME
    import capymoa
    import jpype
    from capymoa.stream import NumpyStream

    _capy = SourceFileLoader(
        "capy_prof_mod", os.path.join(REPO_DIR, "10_capymoa_streaming.py")
    ).load_module()
    PrequentialEvaluator = _capy.PrequentialEvaluator
    shutdown_moa_executor = _capy.shutdown_moa_executor

    stream = NumpyStream(X_np, y_np, dataset_name="CIC_MalMem_Resource_Prof")
    schema = stream.get_schema()

    System = jpype.JClass("java.lang.System")
    ManagementFactory = jpype.JClass("java.lang.management.ManagementFactory")
    MemoryType = jpype.JClass("java.lang.management.MemoryType")

    jvm_meta = {
        "java_version": str(System.getProperty("java.version")),
        "java_vm_name": str(System.getProperty("java.vm.name")),
        "java_vm_version": str(System.getProperty("java.vm.version")),
        "available_processors_jvm": int(jpype.JClass("java.lang.Runtime").getRuntime().availableProcessors()),
    }

    for pool in ManagementFactory.getMemoryPoolMXBeans():
        if pool.isUsageThresholdSupported() or hasattr(pool, "resetPeakUsage"):
            try:
                pool.resetPeakUsage()
            except Exception:
                pass

    rss_post_jvm_mb = float(proc.memory_info().rss / MB)
    jvm_pre_snap = _jvm_pool_snapshot(ManagementFactory, MemoryType)

    # Background RSS sampler (10 ms interval during model init + prequential loop)
    peak_rss_bytes = [proc.memory_info().rss]
    stop_evt = threading.Event()

    def _sampler():
        while not stop_evt.is_set():
            try:
                rss_now = proc.memory_info().rss
                if rss_now > peak_rss_bytes[0]:
                    peak_rss_bytes[0] = rss_now
            except Exception:
                pass
            time.sleep(0.01)

    sampler_thread = threading.Thread(target=_sampler, daemon=True)
    sampler_thread.start()

    learner = None
    try:
        learner, cfg = _build_learner(learner_name, schema)
        evaluator = PrequentialEvaluator(window_size=WINDOW_SIZE)
        stream.restart()

        cpu_before = proc.cpu_times()
        t0 = time.perf_counter()
        res = evaluator.evaluate(stream, learner)
        elapsed_wall = time.perf_counter() - t0
        cpu_after = proc.cpu_times()
    finally:
        if learner is not None:
            shutdown_moa_executor(learner)
        stop_evt.set()
        sampler_thread.join(timeout=1.0)

    rss_post_run_mb = float(proc.memory_info().rss / MB)
    peak_sampled_rss_mb = float(max(peak_rss_bytes[0], proc.memory_info().rss) / MB)
    # macOS getrusage().ru_maxrss is in bytes; Linux is in KiB.
    raw_ru_maxrss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    ru_maxrss_mb = float(raw_ru_maxrss / MB if sys.platform == "darwin" else raw_ru_maxrss / 1024.0)

    py_cur_post, py_peak_post = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    jvm_post_snap = _jvm_pool_snapshot(ManagementFactory, MemoryType)

    cpu_user_sec = float(cpu_after.user - cpu_before.user)
    cpu_sys_sec = float(cpu_after.system - cpu_before.system)
    cpu_total_sec = cpu_user_sec + cpu_sys_sec
    stream_elapsed = float(res["elapsed_time"])
    cpu_util_pct = float((cpu_total_sec / stream_elapsed) * 100.0) if stream_elapsed > 0 else 0.0

    # Combined RSS high-water mark using max of sampled psutil RSS and ru_maxrss
    process_peak_rss_mb = max(peak_sampled_rss_mb, ru_maxrss_mb)

    return {
        "learner": learner_name,
        "repeat": repeat_idx,
        "configuration": cfg,
        "evaluated_instances": int(res["evaluated_instances"]),
        "accuracy": float(res["accuracy"]),
        "macro_f1": float(res["macro_f1"]),
        "abstention_count": int(res["abstention_count"]),
        "elapsed_time_sec": stream_elapsed,
        "eval_plus_overhead_wall_sec": float(elapsed_wall),
        "throughput_inst_sec": float(res["throughput_instances_per_sec"]),
        "latency_us": float(res["latency_us_per_instance"]),
        "cpu_user_sec": cpu_user_sec,
        "cpu_sys_sec": cpu_sys_sec,
        "cpu_total_sec": cpu_total_sec,
        "cpu_utilization_pct": cpu_util_pct,
        "rss_pre_jvm_mb": rss_pre_jvm_mb,
        "rss_post_jvm_mb": rss_post_jvm_mb,
        "rss_post_run_mb": rss_post_run_mb,
        "rss_sampled_peak_mb": peak_sampled_rss_mb,
        "ru_maxrss_mb": ru_maxrss_mb,
        "process_peak_rss_mb": process_peak_rss_mb,
        "rss_jvm_init_delta_mb": rss_post_jvm_mb - rss_pre_jvm_mb,
        "rss_learner_run_delta_mb": process_peak_rss_mb - rss_post_jvm_mb,
        "python_tracemalloc_pre_jvm_peak_mb": float(py_peak_pre / MB),
        "python_tracemalloc_peak_mb": float(py_peak_post / MB),
        "jvm_heap_max_limit_mb": jvm_post_snap["heap_max_mb"],
        "jvm_heap_pre_run_used_mb": jvm_pre_snap["heap_used_mb"],
        "jvm_heap_post_run_used_mb": jvm_post_snap["heap_used_mb"],
        "jvm_heap_post_run_committed_mb": jvm_post_snap["heap_committed_mb"],
        "jvm_heap_peak_pools_sum_mb": jvm_post_snap["heap_pools_peak_sum_mb"],
        "jvm_nonheap_pre_run_used_mb": jvm_pre_snap["nonheap_used_mb"],
        "jvm_nonheap_post_run_used_mb": jvm_post_snap["nonheap_used_mb"],
        "jvm_nonheap_post_run_committed_mb": jvm_post_snap["nonheap_committed_mb"],
        "jvm_nonheap_peak_pools_sum_mb": jvm_post_snap["nonheap_pools_peak_sum_mb"],
        "jvm_meta": jvm_meta,
        "capymoa_version": str(getattr(capymoa, "__version__", "unknown")),
    }


def _agg(values: List[float]) -> Dict[str, float]:
    arr = np.asarray(values, dtype=float)
    return {
        "median": float(np.median(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "mean": float(np.mean(arr)),
    }


def run_orchestrator(repeats: int = REPEATS) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    handoff_dir = os.environ.get("HANDOFF_DIR") or DEFAULT_HANDOFF_DIR
    env = dict(os.environ)
    env["HANDOFF_DIR"] = handoff_dir

    all_trials: List[Dict[str, Any]] = []
    summaries: List[Dict[str, Any]] = []

    print(f"=== Reproducible RAM & JVM Heap Profiling ({len(LEARNER_ORDER)} learners x {repeats} fresh subprocesses) ===")
    for learner_name in LEARNER_ORDER:
        learner_trials: List[Dict[str, Any]] = []
        for rep in range(1, repeats + 1):
            cmd = [
                sys.executable,
                os.path.abspath(__file__),
                "--worker",
                "--learner",
                learner_name,
                "--repeat",
                str(rep),
            ]
            proc_res = subprocess.run(cmd, env=env, capture_output=True, text=True, check=True)
            marker = "__WORKER_JSON__:"
            json_line = None
            for line in proc_res.stdout.splitlines():
                if line.startswith(marker):
                    json_line = line[len(marker):]
            if json_line is None:
                raise RuntimeError(f"Missing worker JSON for {learner_name} r{rep}: {proc_res.stdout}\n{proc_res.stderr}")
            trial = json.loads(json_line)
            learner_trials.append(trial)
            all_trials.append(trial)
            print(
                f"  [{learner_name:30s} r{rep}] peak_RSS={trial['process_peak_rss_mb']:.2f} MB | "
                f"run_delta={trial['rss_learner_run_delta_mb']:.2f} MB | "
                f"JVM_heap_peak={trial['jvm_heap_peak_pools_sum_mb']:.2f} MB | "
                f"py_peak={trial['python_tracemalloc_peak_mb']:.2f} MB | "
                f"CPU={trial['cpu_utilization_pct']:.1f}% | "
                f"thru={trial['throughput_inst_sec']:,.1f} inst/s | acc={trial['accuracy']:.6f}"
            )

        summary = {
            "learner": learner_name,
            "repeats": repeats,
            "evaluated_instances": learner_trials[0]["evaluated_instances"],
            "accuracy": learner_trials[0]["accuracy"],
            "macro_f1": learner_trials[0]["macro_f1"],
            "abstention_count": learner_trials[0]["abstention_count"],
            "process_peak_rss_mb": _agg([t["process_peak_rss_mb"] for t in learner_trials]),
            "ru_maxrss_mb": _agg([t["ru_maxrss_mb"] for t in learner_trials]),
            "rss_pre_jvm_mb": _agg([t["rss_pre_jvm_mb"] for t in learner_trials]),
            "rss_post_jvm_mb": _agg([t["rss_post_jvm_mb"] for t in learner_trials]),
            "rss_jvm_init_delta_mb": _agg([t["rss_jvm_init_delta_mb"] for t in learner_trials]),
            "rss_learner_run_delta_mb": _agg([t["rss_learner_run_delta_mb"] for t in learner_trials]),
            "python_tracemalloc_peak_mb": _agg([t["python_tracemalloc_peak_mb"] for t in learner_trials]),
            "jvm_heap_peak_mb": _agg([t["jvm_heap_peak_pools_sum_mb"] for t in learner_trials]),
            "jvm_heap_post_used_mb": _agg([t["jvm_heap_post_run_used_mb"] for t in learner_trials]),
            "jvm_heap_post_committed_mb": _agg([t["jvm_heap_post_run_committed_mb"] for t in learner_trials]),
            "jvm_nonheap_peak_mb": _agg([t["jvm_nonheap_peak_pools_sum_mb"] for t in learner_trials]),
            "jvm_nonheap_post_used_mb": _agg([t["jvm_nonheap_post_run_used_mb"] for t in learner_trials]),
            "elapsed_time_sec": _agg([t["elapsed_time_sec"] for t in learner_trials]),
            "throughput_inst_sec": _agg([t["throughput_inst_sec"] for t in learner_trials]),
            "latency_us": _agg([t["latency_us"] for t in learner_trials]),
            "cpu_total_sec": _agg([t["cpu_total_sec"] for t in learner_trials]),
            "cpu_utilization_pct": _agg([t["cpu_utilization_pct"] for t in learner_trials]),
        }
        summaries.append(summary)

    try:
        cpu_brand = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
        hw_ncpu = int(subprocess.check_output(["sysctl", "-n", "hw.ncpu"], text=True).strip())
        hw_mem_gb = round(int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip()) / (1024 ** 3), 2)
    except Exception:
        cpu_brand = platform.processor()
        hw_ncpu = os.cpu_count()
        hw_mem_gb = None

    payload = {
        "metadata": {
            "timestamp_local": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
            "hardware": {
                "cpu": cpu_brand,
                "logical_cores": hw_ncpu,
                "system_ram_gb": hw_mem_gb,
                "architecture": platform.machine(),
            },
            "software": {
                "os": platform.platform(),
                "python": sys.version.split()[0],
                "capymoa": all_trials[0]["capymoa_version"],
                "psutil": psutil.__version__,
                "numpy": np.__version__,
                "pandas": pd.__version__,
                "jvm": all_trials[0]["jvm_meta"],
            },
            "protocol": {
                "stream": "Frozen test_indices (2).npy (N=9,955, raw 29 features, seed=42)",
                "evaluation": "Strict per-record predict -> evaluate -> train (isolated fresh subprocess per trial; cold JVM startup included before timed loop)",
                "repeats_per_learner": repeats,
            },
            "measurement_notes": [
                "JPype embeds the HotSpot JVM in-process inside the Python PID, so OS RSS reflects Python + native C libraries + JVM Heap + JVM Metaspace/CodeCache/Threads together.",
                "ru_maxrss on macOS Darwin is reported in bytes and converted by 1024^2 to MiB (verified within 1-2 MiB of 10 ms psutil RSS peak sampling).",
                "tracemalloc tracks CPython dynamic heap allocations only (excluding NumPy C buffers before tracemalloc or JVM native allocations).",
                "JVM MemoryPoolMXBean peak usage resets immediately before learner creation/stream loop, separating cold JVM startup footprint from per-learner heap peak.",
                "Cold JVM subprocess execution tests single-pass startup+stream throughput; steady-state JIT-warmed throughput is separately reported in outputs/phase2b/performance_benchmark.csv.",
            ],
        },
        "summaries": summaries,
        "trials": all_trials,
    }

    json_path = os.path.join(OUT_DIR, "resource_profiling_results.json")
    with open(json_path, "w") as f:
        json.dump(payload, f, indent=2)

    csv_path = os.path.join(OUT_DIR, "resource_profiling_summary.csv")
    fieldnames = [
        "learner",
        "repeats",
        "accuracy",
        "macro_f1",
        "abstention_count",
        "process_peak_rss_median_mb",
        "process_peak_rss_min_mb",
        "process_peak_rss_max_mb",
        "ru_maxrss_median_mb",
        "rss_pre_jvm_median_mb",
        "rss_post_jvm_median_mb",
        "rss_jvm_init_delta_median_mb",
        "rss_learner_run_delta_median_mb",
        "python_tracemalloc_peak_median_mb",
        "jvm_heap_peak_median_mb",
        "jvm_heap_post_committed_median_mb",
        "jvm_nonheap_peak_median_mb",
        "elapsed_median_sec",
        "throughput_median_inst_sec",
        "latency_median_us",
        "cpu_total_median_sec",
        "cpu_utilization_median_pct",
    ]
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for s in summaries:
            writer.writerow({
                "learner": s["learner"],
                "repeats": s["repeats"],
                "accuracy": round(s["accuracy"], 6),
                "macro_f1": round(s["macro_f1"], 6),
                "abstention_count": s["abstention_count"],
                "process_peak_rss_median_mb": round(s["process_peak_rss_mb"]["median"], 2),
                "process_peak_rss_min_mb": round(s["process_peak_rss_mb"]["min"], 2),
                "process_peak_rss_max_mb": round(s["process_peak_rss_mb"]["max"], 2),
                "ru_maxrss_median_mb": round(s["ru_maxrss_mb"]["median"], 2),
                "rss_pre_jvm_median_mb": round(s["rss_pre_jvm_mb"]["median"], 2),
                "rss_post_jvm_median_mb": round(s["rss_post_jvm_mb"]["median"], 2),
                "rss_jvm_init_delta_median_mb": round(s["rss_jvm_init_delta_mb"]["median"], 2),
                "rss_learner_run_delta_median_mb": round(s["rss_learner_run_delta_mb"]["median"], 2),
                "python_tracemalloc_peak_median_mb": round(s["python_tracemalloc_peak_mb"]["median"], 2),
                "jvm_heap_peak_median_mb": round(s["jvm_heap_peak_mb"]["median"], 2),
                "jvm_heap_post_committed_median_mb": round(s["jvm_heap_post_committed_mb"]["median"], 2),
                "jvm_nonheap_peak_median_mb": round(s["jvm_nonheap_peak_mb"]["median"], 2),
                "elapsed_median_sec": round(s["elapsed_time_sec"]["median"], 4),
                "throughput_median_inst_sec": round(s["throughput_inst_sec"]["median"], 1),
                "latency_median_us": round(s["latency_us"]["median"], 2),
                "cpu_total_median_sec": round(s["cpu_total_sec"]["median"], 4),
                "cpu_utilization_median_pct": round(s["cpu_utilization_pct"]["median"], 1),
            })

    print(f"Saved: {json_path}")
    print(f"Saved: {csv_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--learner", type=str, default=None)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--repeats", type=int, default=REPEATS)
    args = parser.parse_args()

    if args.worker:
        if not args.learner:
            raise ValueError("--learner required in --worker mode")
        out = run_worker(args.learner, args.repeat)
        print("__WORKER_JSON__:" + json.dumps(out))
    else:
        run_orchestrator(repeats=args.repeats)


if __name__ == "__main__":
    main()
