# Compound-group cross-validation review

Reviewed: 2026-09-27. The intended evaluation is prediction of unseen molecules.

**Verdict:** Notebook 07 implements repeated stratified group five-fold CV correctly at the raw-SMILES-string level, but does not yet guarantee separation of molecular identities. Standardize and review compound IDs before relying on the results as an unseen-molecule evaluation.

## Findings

### High priority: raw SMILES are not consistent compound IDs

Location: `notebooks/07_Repeated_compound_group_CV.ipynb`, viewer **Code cell 6 / Cell 6 of 7**, section **3. Prepare target** (source line 21 within that cell; notebook JSON line 152):

```python
groups = df_model["SMILES"].astype(str)
```

Different names with exactly the same SMILES already stay together. Equivalent structures expressed with different SMILES strings can be assigned to different groups.

The 513 eligible observations contain 147 raw SMILES strings but 145 canonical isomeric SMILES. Canonicalization here preserves charge and stereochemistry; it does not merge salts, protonation states, or tautomers. These are counts of encoded structures, not independently verified chemical identities.

Reconstructing the exact 50 repeats and five folds with the installed scikit-learn version found canonical-structure overlap between training and evaluation in **131 of 250 splits**, across **48 of 50 repeats**. Two encoded structures, involving five source rows, account for these overlaps:

| Names attached to the shared encoded structure | Excel rows in Raw_Entries | Splits with overlap | Repeats with overlap |
| --- | --- | ---: | ---: |
| PFOSNO / OAmPr-FOSA | 123, 363 | 88 | 44 |
| MeFBSAA / N-MeFBSAA / N-MeFPeSAA | 217, 374, 375 | 72 | 36 |

Some splits contain both structures, so the split counts in this table are not additive. The affected fraction of splits is not the fraction of evaluation observations with overlap. The effect on AUC has not been measured; corrected identities require a new model run.

The N-MeFPeSAA record also has `Perfluoro_Carbon=5` but shares the encoded C4 structure with records carrying `Perfluoro_Carbon=4`. Resolve that identity/structure conflict against the source study before deciding which records should share an ID. Do not silently turn every matching encoded structure into a verified synonym.

### Medium priority: notebook 03 uses a different environmental feature set

Location: `notebooks/03_Model_performance_with_different_descriptors.ipynb`, viewer cell 5, `env_num_cols` definition (notebook JSON line 338).

Notebook 03 requests `S_to_L_Ratio`, which is absent from the workbook. Its available-column filter silently removes it, and the executed output confirms an empty environmental numeric feature list. Notebook 07 requests the present column `S_to_L_Ratio_percent`.

If comparing the corresponding full-feature results in notebooks 03 and 07, the difference cannot be attributed solely to entry-level versus compound-group splitting. Use the same feature definitions for that comparison. Notebook 02 already uses `S_to_L_Ratio_percent`.

## Checks that passed

- `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)` is used for seeds 1 through 50. `groups` is passed into `split` globally, without first dividing by environment or study.
- No raw SMILES group appears in both training and evaluation in any split. Every eligible observation is evaluated exactly once in each repeat.
- Every train and evaluation fold contains both outcome classes. Evaluation folds contain 99–110 observations, including 14–21 No observations. Yes proportions range from 80.2% to 86.1%, compared with 84.0% overall. Approximate stratification is expected under the group constraint.
- All 13 records named 7:3 FTCA, across nine Reference_ID values, remain together in every repeat.
- Split reconstruction is identical across repeated calls with different feature counts. Models and feature sets therefore use matched partitions within a repeat.
- Source inspection confirms that each fold gets a fresh preprocessing/model pipeline. Imputation, scaling, and one-hot encoding are fitted on training rows only. XGBoost class weights are computed from `y_train`. The RDKit descriptor calculations before splitting are deterministic per-molecule calculations, not transformations fitted across observations.
- All 2,250 saved fold-score records have unique model/feature/seed/fold keys. There are nine scores per split. Their saved sample/group counts match the reconstructed folds.
- All 450 seed summaries and nine overall summaries reproduce from the saved fold scores. This checks aggregation; it does not independently reproduce model predictions.
- The executed notebook 07 source matches the current runnable notebook source.

## Recommended correction and reporting

1. Create a reviewed compound table with a stable `Compound_ID`, canonical isomeric SMILES, original names/SMILES, and source provenance. Review conflicting identities and explicitly define how salts, charge states, and stereochemistry are treated. Keep observation rows intact.
2. Map each observation to that ID and use `groups = df_model["Compound_ID"]`. Require nonmissing IDs and valid structures; do not let missing SMILES become a common string group.
3. In each fold, assert that train and evaluation compound IDs are disjoint, and check for overlapping standardized structures. Save observation IDs, compound IDs, repeat/fold membership, and Yes/No counts for reproducibility.
4. Align the notebook 03 environmental column name if making a controlled comparison, then rerun affected analyses and regenerate summaries.
5. Describe the current `± SD` as the standard deviation of the 50 repeat-level mean AUC values. It measures variation with fold assignment, not a 95% confidence interval or 50 independent datasets. AUC is calculated over observation rows, so compounds with many observations have greater influence than compounds with few; grouping alone does not create equal-compound metric weighting.

Until corrected, a precise description is: “Repeated stratified five-fold CV grouped records by their stored SMILES strings; an identity audit detected equivalent encoded structures across some training/evaluation splits.” After correction and verification, the results can support evaluation on held-out compound identities within this dataset. Generalization to unseen studies requires a separate study-group evaluation.

## Scope and evidence

This review reconstructed splits and checked saved summaries; it did not refit models or change notebooks or source data. The audit used scikit-learn 1.9.1 and RDKit 2026.03.6. Detailed fold counts and overlap rows are saved in `compound_group_cv_audit.json` beside this report.

The splitter's group and approximate-stratification behavior is documented in the [scikit-learn StratifiedGroupKFold reference](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html). Training-only preprocessing follows the [scikit-learn data-leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage).
