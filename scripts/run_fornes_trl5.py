"""Print Fornes TRL 5 evidence summary (recomputes bounds from shipped power series)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hvac_opt.fornes_validation import trl5_summary  # noqa: E402


def main() -> int:
    summary = trl5_summary()
    print(json.dumps(summary, indent=2))
    out = ROOT / "docs" / "fornes_trl5_summary.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nWrote {out}")
    print(f"TRL level: {summary['level']}")
    return 0 if summary["level"] >= 5 else 1


if __name__ == "__main__":
    raise SystemExit(main())
