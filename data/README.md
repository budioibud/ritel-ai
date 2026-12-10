# Guide to the aggregate tables

All 11 files in [summary](summary/) are UTF-8 CSVs with a header and one observation per row. They contain study results, without individual ratings, review text, customer identifiers or coordinates. [checksums.sha256](checksums.sha256) lists their SHA-256 hashes relative to the repository root.

| Dataset | Rows | One row represents | Notebook source |
|---|---:|---|---|
| [Spatial split](summary/spatial_split.csv) | 2 | A brand’s development and test grid and block counts | O 12/1 |
| [Sentiment models](summary/sentiment_models.csv) | 10 | A brand, classifier, training setting and evaluation sample | A and I 5/5 |
| [Review counts](summary/review_counts.csv) | 6 | A chain and one predicted polarity across deduplicated reviews | A 6/10, I 7/10 |
| [Feature comparison](summary/feature_comparison.csv) | 4 | A brand and algorithm evaluated with three cumulative predictor sets | O 47/1 |
| [Validation](summary/validation.csv) | 4 | An Optuna study with its selected trial and validation score | O 30/0 |
| [Test models](summary/test_models.csv) | 4 | One tuned algorithm evaluated on a brand’s test grids | O 32/1 |
| [Test screening](summary/test_screening.csv) | 12 | A brand, algorithm and percentage screened on the test set | E 4/0 and 4/1 |
| [Candidate tiers](summary/candidate_tiers.csv) | 12 | An eligible mapped shortlist for one brand, algorithm and tier | E 7/0 |
| [Local drivers](summary/local_drivers.csv) | 12 | Counts of candidates with a network or review feature in the top seven local contributions | O 51/1 |
| [Connectivity](summary/connectivity.csv) | 4 | A brand and algorithm’s top 10% candidate network | O 54/1 |
| [Urban review signals](summary/urban_review_signals.csv) | 6 | A brand and urban context across the full grid | E 15/7 |

## Source key

The numbers above are zero-based cell and output positions in the saved notebook JSON. They are independent of the execution count displayed by Jupyter. The source notebooks remain with the research team because the saved output includes private file locations and examples of individual reviews.

- **A** — `3_project_sentimen_alfamart.ipynb`
- **I** — `3_project_sentimen_indomaret.ipynb`
- **O** — `3_ritelai_optuna_xgboost_geoxgboost_x1_x35_final_20_trials_v4.ipynb`
- **E** — `6_evaluasi_top10_top5_top1_suitability_holdout_dengan_analisis_sentimen_padat_jarang.ipynb`

## Units and interpretation

- `brand` and `algorithm` use lowercase names. `top_percent` is 1, 5 or 10. Use all three fields to join candidate tiers with local driver counts. Never sum nested tiers.
- Precision, recall, macro-F1, ROC-AUC and average precision are fractions between 0 and 1. Columns beginning with `pct_` in the connectivity table are percentages. `lift` is the ratio of precision to the positive share of test grids. `best_trial_number` is the original Optuna identifier.
- `positive_grids` is the number of test grids with a mapped outlet. `hits` is the number of those grids in the exact shortlist. `screened_if_inclusive` shows how many grids would pass a simple score threshold including all ties. The boundary score is displayed to six decimal places. Use the counts for calculations.
- `score_min`, `score_median`, `score_mean` and `score_max` describe scores within a candidate tier. They are model-specific and do not estimate the chance of a profitable store.
- `x26_in_top7` and `reviews_in_top7` count grids with X26 or at least one of X27–X35 among the seven largest absolute local contributions. The groups can overlap. Divide by `candidate_grids` for a share. See the [feature definitions](../DATA_DICTIONARY.md).
- Two candidate centroids within 145 m are adjacent in the connectivity analysis, including diagonal neighbors on a regular 100 m grid. A component is a group connected by such links. An isolated grid has no adjacent candidate.
- The urban classes are study-specific. For each grid, the analysis averages available nonzero values of X27–X30. A mean within 1e-12 of zero is balanced. No available nonzero value is classified as no signal. This rule cannot distinguish all cases of missing and neutral sentiment.
- The review counts cover model predictions on the corpus. Sentiment model accuracy and macro-F1 refer to labeled evaluation samples only.

See [REPRODUCE.md](../REPRODUCE.md) before comparing benchmark, test and deployment outputs.
