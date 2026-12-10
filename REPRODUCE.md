# Checking the published summaries

## Run the checks

From the repository root, use Python 3.9 or newer.

```shell
python tools/check_results.py
```

The last line of a successful run reports `OK  11 tables, 76 rows. SHA-256 and aggregate checks passed.` The program exits with a nonzero code if a table is missing, altered or inconsistent. There is no network access and no package installation. On Windows the CSV files are checked out with LF endings to preserve the published hashes.

## Recalculate a result

For a test population of N cells, select the first ceiling(N × p / 100) cells after sorting by descending score. For tied scores, keep the original row order. In the Alfamart XGBoost run, 25 cells tied at the 10% boundary. Selecting every tied cell would give 13,742 cells. The reported budget is exactly 13,721.

For the 5% Alfamart XGBoost shortlist, the [screening table](data/summary/test_screening.csv) gives 137,207 test grids, 730 positive grids, 6,861 inspected grids and 359 hits.

| Quantity | Calculation | Result |
|---|---|---:|
| Recall | 359 / 730 | 49.18% |
| Precision | 359 / 6,861 | 5.23% |
| Lift | (359 / 6,861) / (730 / 137,207) | 9.83× |

The published ratios are recalculated from integer counts. The other metrics retain the precision shown by the saved notebook outputs. Recomputing ROC-AUC and average precision requires per-grid scores.

## Keep these analyses separate

1. The initial feature comparison used common training and validation areas across the full study region. The rating and text features entered together. Indomaret review coverage expanded later. Subtracting the initial scores from the validation scores does not isolate a tuning effect.
2. The location models used five rotating groups of development blocks for tuning. Each study counted 20 completed or pruned trials. Indomaret XGBoost was tuned again after the review update. GeoXGBoost retained the previous settings. The selected Indomaret XGBoost trial is 14, as recorded in the study summary and test evaluation.
3. The archived split metadata lists 728 positive Alfamart test cells. The separate prediction evaluation reports 730. The shared split table preserves the grid and block counts only. The screening table uses the prediction evaluation denominators of 730 and 696. Do not combine cached positive counts with the evaluation hits. Reconciliation requires comparing grid identifiers and labels in the original files.
4. The test metrics come from the evaluation step. The deployment summary contains earlier Alfamart scores. The candidate and connectivity tables both use 62,589 Indomaret cells for the top 10% per model. An earlier map contains 62,593. These distinct runs should be kept separate.

## Scope of reproducibility

The [table guide](data/README.md) identifies the notebook outputs behind each file. The checks validate the reported aggregates. A full rerun requires the source grid, spatial blocks, outlet locations, review-derived features, trained models or training environment, and row-level predictions. Those files are not bundled here.

For the original workflow, rebuild X26–X35 using the training areas for each validation round. Exclude every training cell’s own outlets. Use development-area outlets to build test features. Only after testing should both algorithms be refitted for candidate mapping. Apply the 250 m same-brand exclusion to new-site maps only.

## Original file layout for researchers with local copies

The final notebooks use `script_processing_dataset/optuna_xgboost_geoxgboost_x1_x35_v2/` below the study data root. These are source paths on the research workstation.

| Subdirectory | Filename | Purpose |
|---|---|---|
| `prepared_folds/{brand}/` | `spatial_holdout_assignment.csv.gz` | Grid ID, block, historical target and assignment |
| `studies/{brand}/{algorithm}/` | `all_trials.csv` | Trial history |
| `holdout_evaluation/{brand}/{algorithm}/` | `holdout_predictions.csv.gz` or `holdout_predictions.csv` | Grid ID, target and test score |
| `top_percent_score_analysis/` | `holdout_top10_top5_top1_metrics.csv` | Original screening summaries |
| `webgis_layers/{brand}/{algorithm}/` | `full_grid_{algorithm}_x1_x35_{brand}.gpkg` | Scores for all grid cells |
| `webgis_layers/{brand}/{algorithm}/` | `candidates_{algorithm}_x1_x35_{brand}_top1_top5_top10.gpkg` | Nested candidate flags and explanations |
| `webgis_layers/{brand}/comparison/` | `{brand}_xgboost_vs_geoxgboost_x1_x35_comparison.gpkg` | Agreement between algorithms |

The final paths use `indomaret`. Some earlier grid scripts use `indomart`. Check the run version and the brand before joining files. A filename match alone does not establish that two exports were produced from the same inputs.
