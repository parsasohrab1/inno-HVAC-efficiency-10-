# HVAC real-meter forecasting benchmark

Read-only offline experiment. Retrieve the exact archived derived daily file
`hvac-opening-hours/results/daily_kwh.csv` in the authorized
`parsasohrab1/articles-products-dev` repository and put it in a local
`research-data/portfolio-hvac/` directory. The source meter data were published
under CC BY 4.0 in Zenodo records 23099351 and 23099489; the upstream source
manifest and aggregation script are in that archive. The file hash is checked
before training. No raw or derived data are re-published here.

Run `python research/portfolio_hvac/run.py research-data/portfolio-hvac/daily_kwh.csv`
with numpy, pandas, scikit-learn and joblib installed. Models and evidence are
written locally. The model is selected by validation MAE only and compared
against persistence and the past-week mean; the final holdout is Nov–Dec 2025.
No observed future weather input or missing-day interpolation is used.

The measured daily series was recovered from the archive, not newly aggregated
from the raw meter files. Two buildings and 17/61 eligible test days are too
limited to claim deployment or measured savings. TRL-5 requires real BMS replay,
opening-hour/comfort evidence, independent building validation and measured
control/operational acceptance.
