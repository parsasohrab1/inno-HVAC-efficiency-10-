# TRL assessment (evidence-based)

**Level reached: TRL 5** for schedule/standby analysis and daily baselines validated on **public building HVAC meter data** in a relevant environment (Fornes town hall and nursery, Spain). Synthetic closed-loop controller components remain at TRL 4.

## Evidence for TRL 5

| Component | Module / artefact | Validated against |
|---|---|---|
| Standby share & schedule upper bounds | `fornes_validation.schedule_bounds` on shipped 5-min power | Recomputed metrics match manuscript goldens within 0.6 pp / 0.6 kWh (`tests/test_fornes_trl5.py`) |
| Building-level energy | Town hall 176 d / 253.0 kWh; Nursery 211 d / 345.1 kWh | Zenodo WeForming Demo 5 meters (CC-BY-4.0) |
| Opening-window sensitivity | Windows 07–15 / 07–18 / 07–22 | All-off outside 07–15: 45.4 % / 41.0 %; outside 07–22: 13.3 % / 10.3 % |
| Standby-only cut outside 07–15 | Same | 4.8 % / 1.7 % (standby alone is small) |
| Daily baseline skill | `results.json` forecast block | Last-week persistence beats ridge and random forest MAE in both buildings |
| Reproducible script | `scripts/run_fornes_trl5.py` | Writes `docs/fornes_trl5_summary.json` |

Data provenance: `data/fornes/README.md`, Zenodo DOIs 10.5281/zenodo.23099351 and 10.5281/zenodo.23099489, NASA POWER temperature.

`pytest` covers synthetic controller/DR/savings tests **and** Fornes TRL 5 tests.

## Findings

- Schedule-based savings claims for small public buildings depend on true opening hours; the dataset does not record occupancy, so windows are assumed.
- Standby below 20 W is only a few percent of energy; large upper bounds appear only under short occupancy windows.
- Trained daily models do not beat last-week persistence here; useful for honest M&V expectations.
- **No control action was applied** — no realised HVAC saving is claimed.

## Still TRL 4 (synthetic)

Setpoint controller, demand-response authorisation, RC thermal day simulation (`controller.py`, `demand_response.py`, `thermal.py`, `simulate.py`) remain laboratory/synthetic.

## Gaps toward TRL 6

1. Closed-loop pilot with recorded opening hours / occupancy and actuator write-back (BMS or smart switches).
2. Baseline vs control periods (or A/B zones) with comfort constraints measured.
3. Protocol layer (MQTT/Modbus/BACnet) and multi-building scale tests.
