# Fornes public-building HVAC meters (TRL 5 evidence)

**Buildings:** Town hall and public nursery, Fornes (Granada, Spain)  
**Source:** WeForming Demo 5 smart-switch HVAC meters  
**Zenodo:** [10.5281/zenodo.23099351](https://doi.org/10.5281/zenodo.23099351), [10.5281/zenodo.23099489](https://doi.org/10.5281/zenodo.23099489) (CC-BY-4.0)  
**Weather:** NASA POWER hourly T2M (`nasa_t2m_fornes_hourly_2025.csv`)  
**Period analysed:** 2025-06-01 … 2025-12-31

## Shipped artefacts

| File | Role |
|------|------|
| `power5min_Town_hall.csv.gz`, `power5min_Nursery.csv.gz` | Cleaned 5-min power used to recompute standby/schedule bounds |
| `results.json` | Full study metrics (golden manuscript numbers) |
| `daily_kwh.csv`, `profile_*.csv`, `forecast_*.csv` | Supporting series for figures / baselines |
| `manifest.json` | Zenodo file hashes for raw re-download |

## Reproduce

```bash
python scripts/run_fornes_trl5.py
pytest -q tests/test_fornes_trl5.py
```

Raw Zenodo CSVs are optional; see `scripts/download_fornes.py` and `manifest.json`.
