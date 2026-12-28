"""Chronological, lag-only benchmark of archived measured HVAC daily consumption."""
import argparse
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import HistGradientBoostingRegressor

SHA256 = "bc2901b4195277e7d134ee881ddc087c4f70302b71920cf70732b830c80c5365"
FEATURES = ["lag1", "lag7", "mean7", "dow_sin", "dow_cos"]


def metrics(y, p):
    err = np.asarray(p)-np.asarray(y)
    return {"mae_kwh": float(np.mean(abs(err))), "rmse_kwh": float(np.sqrt(np.mean(err**2)))}


def models():
    return {"ridge": make_pipeline(StandardScaler(), Ridge(alpha=10)),
            "hist_gradient_boosting": HistGradientBoostingRegressor(max_iter=100, max_leaf_nodes=7, min_samples_leaf=8, random_state=42)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.data.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Archived daily consumption file hash mismatch")
    values = pd.read_csv(args.data, index_col=0, parse_dates=True).sort_index()
    values = values.reindex(pd.date_range("2025-06-01", "2025-12-31"))
    out = args.data.parent / "model_outputs"
    out.mkdir(exist_ok=True)
    result = {"source": "articles-products-dev/hvac-opening-hours/results/daily_kwh.csv (derived from Zenodo 23099351/23099489 measured meters; CC BY 4.0)", "sha256": SHA256,
              "protocol": {"train": "2025-06 through 2025-08", "validation": "2025-09 through 2025-10", "test": "2025-11 through 2025-12", "features": FEATURES, "no_future_weather": True, "missing_days": "no interpolation"},
              "sklearn": sklearn.__version__, "buildings": {},
              "limits": "Derived daily totals, not new raw meter acquisition; two buildings only; no real control intervention, occupancy verification, or independently measured savings."}
    for building in values:
        y = values[building].where(values[building]>=0)
        f = pd.DataFrame({"y": y, "lag1": y.shift(1), "lag7": y.shift(7), "mean7": y.shift(1).rolling(7, min_periods=5).mean()})
        f["dow_sin"] = np.sin(2*np.pi*f.index.dayofweek/7)
        f["dow_cos"] = np.cos(2*np.pi*f.index.dayofweek/7)
        f = f.dropna()
        tr, va, te = f.loc[:"2025-08-31"], f.loc["2025-09-01":"2025-10-31"], f.loc["2025-11-01":]
        if min(map(len, (tr, va, te))) < 10:
            result["buildings"][building] = {"status": "insufficient complete rows", "n_train": len(tr), "n_validation": len(va), "n_test": len(te)}
            continue
        scores = {k: metrics(va.y, va[k]) for k in ("lag1", "lag7", "mean7")}
        for key, model in models().items():
            model.fit(tr[FEATURES], tr.y)
            scores[key] = metrics(va.y, model.predict(va[FEATURES]))
        chosen = min(scores, key=lambda x:scores[x]["mae_kwh"])
        train = pd.concat([tr, va])
        test = {k: metrics(te.y, te[k]) for k in ("lag1", "lag7", "mean7")}
        for key, model in models().items():
            model.fit(train[FEATURES], train.y)
            test[key] = metrics(te.y, model.predict(te[FEATURES]))
            joblib.dump({"model": model, "features": FEATURES, "building": building}, out / f"{building.replace(' ', '_')}_{key}.joblib")
        result["buildings"][building] = {"n_train": len(tr), "n_validation": len(va), "n_test": len(te), "selected_on_validation": chosen, "validation_metrics": scores, "test_metrics": test}
    (out/"results.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
