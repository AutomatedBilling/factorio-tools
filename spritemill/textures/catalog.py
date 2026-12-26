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
    details = "".join(f'<p><b>{label}</b> {r[field]}</p>' for field, label in (
        ("scope", "Use"), ("notes", "Review"), ("replacement", "Replacement"),
        ("developed", "Developed"), ("first_recorded", "First recorded"),
        ("reviewed", "Reviewed")) if r[field])
    return f"""<article id="{key}" data-status="{status}" data-family="{r['family']}">
<a href="renders/{key}.png"><img src="renders/{key}.png" alt="{r['name']} sample" width="840" height="560"></a>
<section><small>{r['family']} · v{r['revision']} <strong>{status}</strong></small>
<h2>{r['name']}</h2><a href="#{key}"><code>{key}</code></a>
<p>{r['description']}</p>{details}</section></article>"""


def page(rows):
    statuses = "".join(f'<option>{s or "Pending"}</option>' for s in STATUSES)
    families = "".join(f'<option>{escape(f)}</option>' for f in sorted({r["family"] for r in rows}))
    legend = "".join(f'<p><b>{s or "Pending"}</b> · {v}</p>' for s, v in STATUSES.items())
    return """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SpriteMill · Finish library</title>
<style>
*{box-sizing:border-box}body{background:#15191c;color:#f3efe8;font:16px/1.45 system-ui;margin:3vw auto;padding:0 3vw;max-width:1750px}
header,nav{display:flex;gap:12px;align-items:center;flex-wrap:wrap}header{justify-content:space-between}
h1,h2{margin:4px 0;line-height:1.15}h1{font-size:clamp(32px,4vw,60px);letter-spacing:-.04em}
small,code,a{color:#efb36a}small{letter-spacing:.08em;text-transform:uppercase;font-weight:600}
nav{position:sticky;top:0;background:#15191cf5;padding:16px 0}input,select,button{font:inherit;background:#252c31;color:inherit;border:1px solid #47535b;border-radius:6px;padding:9px;max-width:100%}
button,summary{cursor:pointer}main{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr))}
article{background:#22282c;border-radius:10px;overflow:hidden;scroll-margin-top:160px}article:target{outline:3px solid #efb36a}
img{display:block;width:100%;height:auto}section{padding:18px}p,output,strong{color:#bcc7cc}p{margin:8px 0;font-size:15px}
strong{float:right}[data-status=Approved] strong{color:#9de3ac}[data-status=Rejected] strong{color:#ff9885}
[data-status=Specialized] strong{color:#8edaff}b{color:#edeae4}a{text-underline-offset:3px}
</style>
<header><div><small>SpriteMill / Materials</small><h1>Finish library</h1></div><a href="catalog.csv">Catalog CSV</a></header>
<p>Same assembly, camera and lighting. Open an image for full resolution. Use the ID below it for feedback.</p>
<details><summary>Review criteria</summary>""" + legend + """</details>
<nav><input type="search" aria-label="Search finishes" placeholder="Search finishes">
<select aria-label="Family"><option value="">All families</option>""" + families + """</select>
<select aria-label="Status"><option value="">All statuses</option>""" + statuses + """</select>
<button>Reset</button><output aria-live="polite"></output></nav>
<main>""" + "\n".join(map(card, rows)) + """</main>
<script>
const [q,f,s]=document.querySelectorAll('input,select'), cards=[...document.querySelectorAll('article')];
function filter(){
 let n=0;
 for(const c of cards){
 c.hidden=!!((f.value&&f.value!==c.dataset.family)||(s.value&&s.value!==c.dataset.status)||
 !c.textContent.toLowerCase().includes(q.value.trim().toLowerCase()));
 if(!c.hidden)n++;
 }
 document.querySelector('output').value=n+' of '+cards.length;
}
document.querySelector('nav').oninput=filter;
document.querySelector('button').onclick=()=>{q.value=f.value=s.value='';filter()};
filter();
</script></html>
"""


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

