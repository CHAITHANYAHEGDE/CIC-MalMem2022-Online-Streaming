"""
Centralized Project Configuration
CIC-MalMem-2022 Research Pipeline
"""

import os

# Base Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join("/Users/chaithanyahegde/Downloads", "MalMem2022_Binary_Clean.csv")

MODELS_DIR = os.path.join(BASE_DIR, "models")
FIGURES_DIR = os.path.join(BASE_DIR, "figures")
OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Global Reproducibility Seed
RANDOM_SEED = 42

# Environment Variables
JAVA_HOME = "/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"

# Feature Selection
SELECTED_14_FEATURES = [
    'handles.ndesktop', 'svcscan.nservices', 'pslist.nppid', 'malfind.commitCharge',
    'handles.nsemaphore', 'svcscan.nactive', 'ldrmodules.not_in_load',
    'ldrmodules.not_in_load_avg', 'pslist.avg_handlers', 'handles.nsection',
    'dlllist.avg_dlls_per_proc', 'handles.nmutant', 'handles.nkey',
    'malfind.ninjections'
]

# Hyperparameter Optimization Defaults
OPTUNA_N_TRIALS = 5
OPTUNA_TIMEOUT = 300
