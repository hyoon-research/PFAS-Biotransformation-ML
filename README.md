# PFAS Biotransformation Machine Learning

For local use, follow [LOCAL_SETUP.md](LOCAL_SETUP.md) to create the Python environment, then double-click `Start_Jupyter.command` on macOS to open JupyterLab. See [RUN_RESULTS.md](RUN_RESULTS.md) for verified execution results and [the compound-group CV review](reviews/compound_group_cv_review.md) for known analysis limitations. The unmodified Colab notebooks are in `original-notebooks/`.

This repository contains the curated PFAS biotransformation database and machine-learning workflow associated with the manuscript:

**A Curated Literature-Derived Database and Machine Learning Framework for Predicting Condition-Dependent PFAS Biotransformation**

## Overview

This project compiles literature-reported PFAS biotransformation observations into an entry-level database, where each entry represents a compound-condition-study observation. The workflow integrates RDKit-derived molecular descriptors, PFAS-specific descriptors, and environmental descriptors to predict binary PFAS biotransformation outcomes.

The repository includes scripts for descriptor generation, preprocessing, model training, feature-set comparison, SHAP analysis, scenario prediction, and figure generation.

## Repository Structure

```text
PFAS-Biotransformation-ML/
│
├── README.md
├── LICENSE
├── DATA_LICENSE.md
├── requirements.txt
├── requirements-local.txt
├── requirements-lock.txt
├── environment.yml
├── .gitignore
├── LOCAL_SETUP.md
├── RUN_RESULTS.md
├── Start_Jupyter.command
│
├── data/
│   └── PFAS_biotransformation_entry_level_template_V3.xlsx
│
├── notebooks/
│   ├── 01_Dataset_distribution.ipynb
│   ├── 02_Model_evaluation.ipynb
│   ├── 03_Model_performance_with_different_descriptors.ipynb
│   ├── 04_SHAP_analysis.ipynb
│   ├── 05_Observation_vs_prediction.ipynb
│   ├── 06_Environmental_scenario_prediction.ipynb
│   └── 07_Repeated_compound_group_CV.ipynb
│
├── original-notebooks/   # Unmodified Colab notebooks
├── executed/            # Executed local notebooks and HTML exports
├── results/             # Figures, tables, and execution summaries
├── reviews/             # Compound-group CV audit and findings
├── scripts/             # Local adaptation, execution, and verification
└── figures/             # Existing figure directory
```
