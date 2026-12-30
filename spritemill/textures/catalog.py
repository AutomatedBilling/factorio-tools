"""Validate the CSV and publish a self-contained offline index beside it."""
import csv
import re
import sys
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATUSES = {
    "Approved": "Preferred for new work",
    "Specialized": "Approved for the specified application",
    "Experimental": "Material development only",
    "Deprecated": "Historical compatibility only",
    "Rejected": "Excluded from new work",
    "": "Awaiting review",
}


def read_catalog():
    with (ROOT / "catalog.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = {r["id"] for r in rows}
    if not rows or len(ids) != len(rows):
        raise ValueError("Empty catalog or duplicate IDs")
    images = {p.stem for p in (ROOT / "renders").glob("*.png")}
    if images != ids:
        raise ValueError(f"Unmatched previews or IDs: {images ^ ids}")
    for r in rows:
        key = r["id"]
        if not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", key) or int(r["revision"]) < 1:
            raise ValueError(key)
        if None in r or None in r.values() or not r["name"] or not r["description"]:
            raise ValueError(f"Incomplete row for {key}")
        if r["kind"] not in ("Effect", "Material"):
            raise ValueError(f"Invalid kind for {key}")
        if r["status"] not in STATUSES or (r["status"] == "Specialized" and not r["scope"].strip()):
            raise ValueError(f"Invalid status or missing specialized scope for {key}")
        if r["replacement"] and r["replacement"] not in ids - {key}:
            raise ValueError(f"Invalid replacement for {key}")
        for field in ("developed", "first_recorded", "reviewed"):
            if r[field]:
                date.fromisoformat(r[field])
    return rows


def card(row):
    r = {k: escape(v) for k, v in row.items()}
    key = r["id"]
    status = r["status"] or "Pending"
    # Only the B2 assembly has the extra margin. Keep other samples intact.
    model = " gearbox" if status == "Approved" and r["family"] != "Gem" else ""
    details = "".join(f'<dt>{label}</dt><dd>{r[field]}</dd>' for field, label in (
        ("id", "ID"), ("alias", "Former name"), ("scope", "Use"),
        ("notes", "Review"), ("replacement", "Replacement"),
        ("developed", "Developed"), ("first_recorded", "First recorded"),
        ("reviewed", "Reviewed")) if r[field])
    return f"""<article id="{key}" data-status="{status}" data-family="{r['family']}">
<a class="sample{model}" href="renders/{key}.png" aria-label="Open full-size {r['name']}" aria-describedby="tip-{key}">
<img src="renders/{key}.png" alt="{r['name']} sample" width="840" height="560">
<span class="tip" id="tip-{key}" role="tooltip">{r['description']}</span></a>
<div class="caption"><h3>{r['name']}</h3>
<div class="meta"><span class="status">{status}</span><span>{r['family']}</span><span>v{r['revision']}</span>
<button class="info" aria-label="More info about {r['name']}" aria-haspopup="dialog">More info</button></div></div>
<dl hidden>{details}</dl></article>"""


def page(rows):
    options = [s or "Pending" for s in STATUSES]
    statuses = "".join('<option' + (' selected' if s == 'Approved' else '') +
                       f'>{s}</option>' for s in options)
    families = "".join(f'<option>{escape(f)}</option>' for f in sorted({r["family"] for r in rows}))
    template = (ROOT / "catalog-template.html").read_text(encoding="utf-8")
    for kind in ("Effect", "Material"):
        cards = "\n".join(card(r) for r in rows if r["kind"] == kind)
        template = template.replace("<!--" + kind + "-->", cards)
    return template.replace("<!--statuses-->", statuses).replace("<!--families-->", families)


if __name__ == "__main__":
    rows = read_catalog()
    index = ROOT / "index.html"
    html = page(rows)
    if "--check" in sys.argv:
        if index.read_text(encoding="utf-8") != html:
            raise SystemExit("Stale index. Run py -3 textures/catalog.py")
    else:
        index.write_text(html, encoding="utf-8")
    print(f"Validated {len(rows)} finishes")

