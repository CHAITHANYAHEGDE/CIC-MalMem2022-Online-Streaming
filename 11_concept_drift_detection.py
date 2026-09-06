"""
Module:
  11_concept_drift_detection.py
Extracted from:
  Notebook: CIC_MalMem2022_Advanced_Binary_Malware_CRH_FINAL_3.ipynb
  Original notebook cells: Cells 395 – 405
Purpose:
  Monitors prequential prediction error streams using non-parametric ADWIN and DDM drift detectors.
Dependencies:
  - config.py
  - 10_streaming_machine_learning.py
"""

import os
import config
os.environ['JAVA_HOME'] = config.JAVA_HOME

import numpy as np
import capymoa
from capymoa.stream import NumpyStream
from capymoa.classifier import HoeffdingTree
from capymoa.drift.detectors import ADWIN, DDM

def monitor_drift(X_stream: np.ndarray, y_stream: np.ndarray) -> dict:
    """
    Monitors prequential error stream with ADWIN and DDM.
    """
    print("=== Module 11: Concept Drift Detection ===")
    stream = NumpyStream(X_stream, y_stream, dataset_name='CIC_Drift_Stream')
    schema = stream.get_schema()
    
    # ADWIN and DDM
    stream.restart()
    adwin = ADWIN(delta=0.002)
    ddm = DDM()
    ht_ad = HoeffdingTree(schema=schema)
    adwin_drifts = []
    ddm_drifts = []
    total = 0
    while stream.has_more_instances():
        inst = stream.next_instance()
        pred = ht_ad.predict(inst)
        is_corr = int(pred == inst.y_index)
        total += 1
        adwin.add_element(1 - is_corr)
        if adwin.detected_change():
            adwin_drifts.append(total)
        ddm.add_element(1 - is_corr)
        if ddm.detected_change():
            ddm_drifts.append(total)
        ht_ad.train(inst)
        
    print(f"ADWIN Drift Points Detected: {len(adwin_drifts)}")
    print(f"DDM Drift Points Detected: {len(ddm_drifts)}")
    return {"adwin_drifts": len(adwin_drifts), "ddm_drifts": len(ddm_drifts)}

if __name__ == "__main__":
    print("Module 11 loaded.")
