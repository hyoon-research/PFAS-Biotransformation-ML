# PFAS Biotransformation Machine Learning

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
├── environment.yml
├── .gitignore
│
├── data/
│   └── PFAS_Biotransformation_Database.xlsx
│
├── notebooks/
│   ├── 01_Dataset_distribution.ipynb
│   ├── 02_Model_evaluation.ipynb
│   ├── 03_Model_performance_with_different_descriptors.ipynb
│   ├── 04_SHAP_analysis.ipynb
│   ├── 05_Observation_vs_prediction.ipynb
│   ├── 06_Environmental_scenario_prediction.ipynb
│   └── 07_Repeated_compound-group-CV.ipynb
│
├── figures/
│   ├── Figure1.pdf
│   ├── Figure2.pdf
│   ├── Figure3.pdf
│   ├── Figure4.pdf
│   ├── Figure5.pdf
│   └── Figure6.pdf
│
├── output/
│   ├── Cross_validation_results.csv
│   ├── Performance_metrics.csv
│   ├── SHAP_values.csv
│   └── Scenario_predictions.csv
│
└── notebooks/
    └── Example_workflow.ipynb
