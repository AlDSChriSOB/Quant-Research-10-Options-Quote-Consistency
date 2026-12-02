import argparse, csv, io, json, zipfile, urllib.request, sys
from hashlib import sha256
from html import escape
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--archive',type=Path)
args=p.parse_args()
sys.argv=sys.argv[:1]
URL="https://datashop.cboe.com/download/sample/215"
TITLE="Options quote-slice consistency"
DOC="https://datashop.cboe.com/option-quote-intervals"
NOTES="This uses the Cboe public market-data sample. Groups are same root, underlying, quote timestamp, expiry, and option type; adjacent-strike monotonicity and convexity are screened with spreads. Quotes with no two-sided positive size, invalid prices or duplicate strikes are excluded. Flags do not establish executable arbitrage: size, fees, timing, fills and exercise constraints matter. No calendar or IV calibration claims."
raw=args.archive.read_bytes() if args.archive else urllib.request.urlopen(URL,timeout=40).read()
z=zipfile.ZipFile(io.BytesIO(raw))

from run import audit
inner=[x for x in z.namelist() if x.endswith("3600sec_2023-09-21.zip")][0]
with zipfile.ZipFile(io.BytesIO(z.read(inner))) as iz:
    f=io.TextIOWrapper(iz.open(next(x for x in iz.namelist() if x.endswith(".csv"))),encoding="utf-8-sig")
    rows={}; dropped=dupes=0; duplicated=set()
    for r in csv.DictReader(f):
        if not (0<float(r["bid"])<=float(r["ask"]) and int(r["bid_size"])>0 and int(r["ask_size"])>0):
            dropped+=1; continue
        key=(r["underlying_symbol"]+"/"+r["root"],r["quote_datetime"],r["expiration"],r["option_type"],float(r["strike"]))
        if key in rows or key in duplicated:
            dupes+=1; duplicated.add(key); rows.pop(key,None); continue
        rows[key]=dict(zip(("symbol","quote_time","expiration","side","strike"),key),bid=r["bid"],ask=r["ask"])
    result=audit(rows.values())
    detail=result.pop("detail")
    result.update(accepted_quotes=len(rows),invalid_or_one_sided_quotes=dropped,duplicate_quote_keys=len(duplicated),source_day="2023-09-21")
    result["positive_midpoint_residuals"]=sum(x["mid_residual_in_half_spreads"] is not None and x["mid_residual_in_half_spreads"]>1e-10 for x in detail)
    assert result["checks"]>100

result={"dataset_url":URL,"source_archive_sha256":sha256(raw).hexdigest(),"metrics":result}
formatted=json.dumps(result,indent=2,ensure_ascii=False)
Path("results.json").write_text(formatted+"\n",encoding="utf-8")
Path("index.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+escape(TITLE)+'</title><style>body{font:1rem system-ui;margin:auto;padding:1rem;max-width:55rem;background:#ebf1f6;color:#173042}main{background:white;border-radius:12px;padding:1rem}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style><main><h1>'+escape(TITLE)+'</h1><p>'+escape(NOTES)+'</p><p><a href="'+DOC+'">Source methodology</a> | <a href="results.json" download>Download results JSON</a></p><h2>Observed results and provenance</h2><pre>'+escape(formatted)+'</pre></main></html>',encoding="utf-8")
print(TITLE, "success")

