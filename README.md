# RitelAI | Retail site screening in Greater Jakarta

How much of the existing store network can a planner find by inspecting just 5% of a citywide grid ranking? In Greater Jakarta, XGBoost recovered **359 of 730 Alfamart grids** and **360 of 696 Indomaret grids** with a store in the test areas. Those counts correspond to 49.18% and 51.72% recall.

This repository accompanies *RitelAI: Integrating Geospatial Data and Consumer Sentiment for Retail Store Location Recommendation in Greater Jakarta* by Budi Prasetyo Nugroho and Alexander Agung Santoso Gunawan.

[Explore the WebGIS](https://www.geoairitel.budi-carto.my.id/) · [Browse the 11 CSV tables](data/summary/) · [Read the data guide](data/README.md) · [Check the results](REPRODUCE.md)

## What you can do here

- Compare XGBoost and GeoXGBoost at screening budgets of 1%, 5% and 10%.
- Check which sentiment classifier was selected for each chain and how often reviews appear among the strongest local drivers.
- Compare the size and connectivity of candidate areas after applying the distance rule for new stores.

The release contains **76 aggregate records in 11 CSV files**, a predictor dictionary and a Python validation script. The CSVs come from saved outputs in four executed research notebooks. Full GeoPackages, per-grid predictions, fitted models, notebooks, source rasters and individual reviews are outside this release. The available tables support checking the reported results. Retraining requires the original research inputs.

## How to read the test results

The unit is a 100 × 100 m grid cell. A positive grid contains at least one mapped outlet of the brand. Several stores in the same grid count once. The two models for a brand inspect the same number of grids, although their lists may contain different locations.

| Brand | Model | Grids inspected | Outlet grids found | Recall | Precision |
|---|---|---:|---:|---:|---:|
| Alfamart | XGBoost | 6,861 | 359 of 730 | 49.18% | 5.23% |
| Alfamart | GeoXGBoost | 6,861 | 315 of 730 | 43.15% | 4.59% |
| Indomaret | XGBoost | 6,853 | 360 of 696 | 51.72% | 5.25% |
| Indomaret | GeoXGBoost | 6,853 | 311 of 696 | 44.68% | 4.54% |

Source data are in [test_screening.csv](data/summary/test_screening.csv). Recall divides the number found by all positive grids in the test area. Precision divides it by the number inspected. For example, 359 / 730 measures coverage of known Alfamart locations, while 359 / 6,861 measures the concentration of known locations on the shortlist.

Only about one in 200 test grids contains an outlet. At the 5% budget, the XGBoost shortlists concentrate those grids by about ten times compared with random selection. A grid without an existing outlet may still be suitable for a future store. The study has no sales, profit or closure labels.

## From the study area to the shortlist

1. **Build the grid.** The Greater Jakarta study area covers Jakarta, Bogor, Depok, Tangerang and Bekasi. The 685,318 cells are grouped into 7,278 spatial blocks of 1 × 1 km. The [predictor dictionary](DATA_DICTIONARY.md) describes geospatial conditions (X1–X25), same-brand outlet counts within 500 m (X26), and rating and sentiment features (X27–X35).
2. **Classify reviews.** The review workflow uses separate training, validation and test samples in a 70/15/15 split. Validation macro-F1 selected IndoBERT for Alfamart and IndoRoBERTa for Indomaret. The two models classified 118,604 and 74,437 deduplicated reviews, respectively. A review can mention several aspects, each of which inherits the polarity of the entire review.
3. **Train and validate location models.** For each brand, 5,822 blocks form the development set and 1,456 form the test set. Four development groups supply the training data while a fifth provides validation data. Each group serves once for validation. Outlet counts and review features are rebuilt from training areas, excluding each training grid’s own outlets. Optuna compares settings using the combined validation predictions.
4. **Compare on the test areas.** Average precision determines the algorithm choice for each brand. Recall at a fixed budget describes how many locations a team would recover. The test data also informed algorithm selection, so a new region or period is needed for an independent estimate of the selected model’s performance.
5. **Map potential sites.** Both models are refitted using a sample from the full study area. The candidate pool excludes occupied grids and centroids within 250 m of a same-brand outlet. Each model then ranks eligible grids. The resulting lists are nested, so the top 1% is part of the top 5% and 10%.

## Why the map can tell a different story

The 5% **test** list above includes existing outlets. The 5% **candidate** list contains 31,161 eligible Alfamart grids or 31,295 eligible Indomaret grids per model. These two exercises have different denominators and answer different questions.

For Alfamart, GeoXGBoost grouped more candidates together and left fewer isolated cells. That may help a survey team visit several adjoining sites in a single trip. For Indomaret, GeoXGBoost produced both more neighbors per grid and more isolated sites. The [connectivity table](data/summary/connectivity.csv) captures both patterns.

Main-road access and competitor proximity often carry more weight than reviews. A rating or sentiment feature appeared among the seven largest local contributions for 18.84% of Alfamart and 18.30% of Indomaret XGBoost candidates in the top 10%. XGBoost uses direct TreeSHAP. GeoXGBoost uses a fitted surrogate. [Local driver counts](data/summary/local_drivers.csv) summarize model behavior and cannot establish the effect of opening a store.

## Check the data

Download or clone this repository, open a terminal at its root, and run the following command with Python 3.9 or newer. The checker uses the standard library and works offline.

```shell
python tools/check_results.py
```

On Windows, `py -3 tools/check_results.py` also works. The checker verifies the file hashes, recalculates precision, recall and lift from counts, and checks agreement across the model, driver and connectivity tables. See [reproduction notes](REPRODUCE.md) for source versions and the distinction between cached split counts and actual test results.

## Use and citation

A suitability score is a relative ranking. Before committing to a location, check access from the street, parcel availability, parking, local competition, rent, zoning, flood risk and operating costs.

Cite the [repository](https://github.com/budioibud/ritel-ai) with the commit identifier used for your analysis. [CITATION.cff](CITATION.cff) provides machine-readable metadata. The [MIT license](LICENSE) covers repository code and documentation. [Data licensing and third-party terms](LICENSE-DATA.md) describe attribution and the limits on redistribution of source data.
