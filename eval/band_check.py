"""Band accuracy (DP2): do the career bands match the known rank of ~10 scholars?

    python -m eval.band_check                # reads eval/band_truth.csv, writes eval/out/band_check.json

eval/band_truth.csv columns:
  name          display name (for the report only)
  openalex_id   OpenAlex author id (A...) -- required: name search is ambiguous
  rank          phd | postdoc | assistant | associate | full
  phd_year      year of the PhD if known (else empty)
  source        where the rank comes from (faculty page URL, CV, "self")

Expected band from rank: phd, postdoc, assistant -> early; associate -> mid; full -> senior.
Rank is a coarse truth (an associate professor 16 years after the first paper is "senior" by our
rule), so the report also shows years since PhD, where known, beside the career years we
compute. The band is the pipeline's own (app.backend.pipeline._seniority), with the reference
year = this year; if that function is not importable, the contract rule on the first
OpenAlex year is used and the report says so.
"""
from __future__ import annotations

import csv
import sys
from datetime import date

from app.backend.openalex import OpenAlex

from .common import EVAL_DIR, OUT_DIR, author_profiles, first_year, write_json

TRUTH = EVAL_DIR / "band_truth.csv"
EXPECT = {"phd": "early", "postdoc": "early", "assistant": "early", "associate": "mid", "full": "senior"}


def band_rule(profile: dict, ref_year: int) -> tuple[str | None, int | None]:
    fy, _ = first_year(profile)
    if fy is None:
        return None, None
    career = ref_year - fy
    return ("early" if career < 8 else "senior" if career >= 15 else "mid"), career


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if not TRUTH.exists():
        raise SystemExit(f"missing {TRUTH}: see the docstring for its columns")
    rows = [r for r in csv.DictReader(TRUTH.open(encoding="utf-8")) if (r.get("openalex_id") or "").strip()]
    oa = OpenAlex()
    ref_year = date.today().year
    profiles = author_profiles(oa, [r["openalex_id"].strip() for r in rows])
    try:
        from app.backend.pipeline import _seniority  # noqa: WPS433 (private on purpose)
        source = "pipeline._seniority"
    except Exception:
        _seniority = None
        source = "contract rule on first OpenAlex year (pipeline not importable)"
    out = []
    for r in rows:
        aid = r["openalex_id"].strip()
        prof = profiles.get(aid)
        if _seniority and prof:
            sen, band = _seniority(oa, aid, prof, [], ref_year, {})
            career = (sen or {}).get("career_years")
            # the "no papers" note is an artifact of passing no works here; keep the rest
            note = "; ".join(n for n in ((sen or {}).get("note") or "").split("; ")
                             if n and not n.startswith("no papers")) or None
        else:
            band, career = band_rule(prof or {}, ref_year)
            note = None
        expected = EXPECT.get(r["rank"].strip().lower())
        phd = int(r["phd_year"]) if (r.get("phd_year") or "").strip().isdigit() else None
        out.append({"name": r["name"], "openalex_id": aid, "rank": r["rank"], "expected": expected,
                    "band": band, "match": band == expected, "career_years": career,
                    "years_since_phd": (ref_year - phd) if phd else None, "note": note,
                    "source": r.get("source")})
    acc = sum(o["match"] for o in out) / len(out) if out else None
    write_json(OUT_DIR / "band_check.json", {"measured": date.today().isoformat(), "band_source": source,
                                             "accuracy": acc, "n": len(out), "rows": out})
    print(f"band source: {source}")
    for o in out:
        print(f"  {'OK ' if o['match'] else 'MISS'} {o['name']:30s} rank {o['rank']:9s} expected "
              f"{o['expected']:6s} got {str(o['band']):6s} career {o['career_years']} "
              f"since PhD {o['years_since_phd']} {o['note'] or ''}")
    print(f"accuracy {acc:.0%} on {len(out)}" if acc is not None else "no rows")


if __name__ == "__main__":
    main()
