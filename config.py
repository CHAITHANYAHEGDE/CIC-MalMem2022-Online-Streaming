"""
Centralized Project Configuration
CIC-MalMem-2022 Online Streaming Pipeline

Only constants actively used by the online pipeline are retained here.
Offline-only constants (SELECTED_14_FEATURES, DATASET_PATH, MODELS_DIR,
FIGURES_DIR, LOGS_DIR, OPTUNA_N_TRIALS, OPTUNA_TIMEOUT) have been removed;
they belonged to the separate offline pipeline and had zero references in
this repository.
"""

import os

# Java runtime required by CapyMOA / MOA.
# Override via JAVA_HOME environment variable if your JDK is installed elsewhere.
JAVA_HOME = os.environ.get(
    "JAVA_HOME",
    "/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home",
)
