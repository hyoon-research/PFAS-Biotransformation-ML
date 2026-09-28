# Notebook execution results

Generated: 2026-09-28T17:31:20.639564+00:00

| Notebook | Status | Code cells | Seconds |
| --- | --- | ---: | ---: |
| [01_Dataset_distribution.ipynb](executed/01_Dataset_distribution.ipynb) | Passed | 6 | 49.59 |
| [02_Model_evaluation.ipynb](executed/02_Model_evaluation.ipynb) | Passed | 5 | 71.61 |
| [03_Model_performance_with_different_descriptors.ipynb](executed/03_Model_performance_with_different_descriptors.ipynb) | Passed | 6 | 204.78 |
| [04_SHAP_analysis.ipynb](executed/04_SHAP_analysis.ipynb) | Passed | 5 | 44.4 |
| [05_Observation_vs_prediction.ipynb](executed/05_Observation_vs_prediction.ipynb) | Passed | 5 | 12.46 |
| [06_Environmental_scenario_prediction.ipynb](executed/06_Environmental_scenario_prediction.ipynb) | Passed | 4 | 20.88 |
| [07_Repeated_compound_group_CV.ipynb](executed/07_Repeated_compound_group_CV.ipynb) | Passed | 5 | 682.59 |

Generated result files: 36 .csv, 11 .png, 11 .svg, 1 .xlsx.

Results are stored in `results/<notebook name>/`; HTML exports and executed notebook copies are in `executed/`.

## Validation

- Each notebook runs in a fresh Python 3.11 kernel.
- A passed notebook has executed every code cell, contains no error outputs, and matches the local source cells.
- Original notebooks are preserved in `original-notebooks/`; the bundled dataset is unchanged.
- Notebook 03 retains 5,000 bootstrap resamples; notebook 07 retains 50 repeats and five folds.

Verified repeated validation: **2,250 fold results**, covering all 50 seeds, five folds, three models, and three feature sets.

## Local changes

- Replaced Colab uploads with the bundled workbook path.
- Installed missing RDKit/statsmodels dependencies and removed notebook-time package installs.
- Added separate output folders, a named kernel, a launcher, and an execution script.
- Limited model CPU workers to four by default; retained hyperparameters, random seeds, and resampling settings.

The run emitted pandas deprecation notices and Matplotlib font/layout warnings. They did not stop execution. The saved SHAP plot was visually checked and remained readable.

See [LOCAL_SETUP.md](LOCAL_SETUP.md) for interactive use and environment recreation.

## Interpretation

Execution success does not validate the scientific evaluation design. See [the compound-group CV review](reviews/compound_group_cv_review.md) for known grouping and feature-definition issues. No compound-ID corrections, multicollinearity diagnostics, or hyperparameter searches are included in this run.
