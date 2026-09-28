# PFAS notebooks: local setup

The notebooks can run locally using the bundled dataset. The original Colab notebooks and their saved outputs are preserved in `original-notebooks/`.

Create the environment described below before launching Jupyter for the first time. The launcher is for macOS; the terminal runner also works from a configured Python environment.

## Open and run interactively

Double-click `Start_Jupyter.command` in Finder, or run:

```sh
cd /path/to/PFAS-Biotransformation-ML
./Start_Jupyter.command
```

Open a file under `notebooks/`, select **Python (PFAS ML)**, and use **Run → Run All Cells**. The first setup cell locates the bundled Excel dataset and selects that notebook's output folder automatically. Restart the kernel before switching notebooks in a shared console.

- `notebooks/`: adapted, runnable local notebooks.
- `original-notebooks/`: unmodified copies from the zip, including the authors' saved outputs.
- `executed/`: freshly executed notebooks and HTML exports with outputs visible.
- `results/<notebook name>/`: generated figures, CSV tables, workbooks, and `execution.json` status/timing.
- `.local-setup/run-*.log`: execution logs.

## Run from the terminal

```sh
.venv/bin/python scripts/run_notebooks.py
# Run selected notebooks:
.venv/bin/python scripts/run_notebooks.py 01 04
```

The runner starts a fresh kernel for each notebook, stops a notebook at its first error, checkpoints outputs, and continues to the next notebook. It returns a nonzero exit code if any notebook failed. Rerunning a notebook replaces its corresponding files in `executed/` and `results/`.

Notebook 07 retains all **50 repeats × 5 folds × 3 models × 3 feature sets** (2,250 fits). Notebook 03 retains all **5,000 bootstrap resamples**. The model hyperparameters, random seeds, feature definitions, data, and validation design remain as supplied. Local parallelism defaults to four workers; set `PFAS_N_JOBS` to adjust it.

## Environment

The verified local run used Python 3.11.12 on macOS, consistent with the Python 3.11 requirement in `environment.yml`. `requirements-local.txt` adds missing RDKit and statsmodels imports and local execution tools. Pandas is kept below version 3 to retain the dataframe behavior used by these notebooks. `requirements-lock.txt` records the package versions from that macOS environment; it is an environment snapshot, not a lock file verified on every platform.

To recreate the environment with uv:

```sh
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements-lock.txt
.venv/bin/python -m ipykernel install --prefix "$PWD/.venv" --name pfas-ml --display-name 'Python (PFAS ML)'
```

If a platform-specific pinned package is unavailable, use `requirements-local.txt` instead of `requirements-lock.txt` and record the resolved versions for that run. From the repository root, the platform-independent Jupyter launch command is:

```sh
.venv/bin/python -m jupyterlab
```

The local adaptations replace Colab uploads and package-install cells, add explicit data/output paths, and bound CPU parallelism. `scripts/adapt_for_local.py` reproduces these changes from `original-notebooks/`; running it clears the local source notebooks' saved outputs.

## Interpretation of the saved results

Successful execution verifies that the supplied workflow runs; it does not resolve the modeling issues identified during review. See [the compound-group CV review](reviews/compound_group_cv_review.md) for the raw-SMILES grouping overlap and the notebook 03 environmental-column mismatch. The dataset and modeling choices remain unchanged. Multicollinearity diagnostics and nested hyperparameter tuning have not been added.
