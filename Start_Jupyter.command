#!/bin/zsh
set -eu
PFAS_PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PFAS_PROJECT_DIR"
export IPYTHONDIR="$PFAS_PROJECT_DIR/.local-setup/ipython"
export JUPYTER_CONFIG_DIR="$PFAS_PROJECT_DIR/.local-setup/jupyter-config"
export JUPYTER_RUNTIME_DIR="$PFAS_PROJECT_DIR/.local-setup/jupyter-runtime"
export MPLCONFIGDIR="$PFAS_PROJECT_DIR/.local-setup/matplotlib"
export PFAS_N_JOBS="${PFAS_N_JOBS:-4}"
export OMP_NUM_THREADS="$PFAS_N_JOBS"
export OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
mkdir -p "$IPYTHONDIR" "$JUPYTER_CONFIG_DIR" "$JUPYTER_RUNTIME_DIR" "$MPLCONFIGDIR"
exec "$PFAS_PROJECT_DIR/.venv/bin/jupyter" lab --ip=127.0.0.1 --port=8890 --port-retries=20 --ServerApp.root_dir="$PFAS_PROJECT_DIR" "$@"
