import argparse, csv, math, json
from collections import defaultdict

def audit(rows):
    groups=defaultdict(dict)
    for r in rows:
        key=(r["symbol"],r["quote_time"],r["expiration"],r["side"].upper())
        if not all(key) or key[-1] not in ("C","P"): raise ValueError("missing contract/snapshot metadata")
        k,b,a=map(float,(r["strike"],r["bid"],r["ask"]))
        if not all(map(math.isfinite,(k,b,a))) or not (k>0 and 0<=b<=a and a>0) or k in groups[key]:
            raise ValueError("bad or duplicate option quote")
        groups[key][k]=(b,a)
    if not groups: raise ValueError("no data")
    findings=[]
    for key,series in groups.items():
        rows=sorted(series.items())
        for (lo,(lb,la)),(hi,(hb,ha)) in zip(rows,rows[1:]):
            violation=(hb-la if key[-1]=="C" else lb-ha)
            mid_delta=(hb+ha-la-lb)/2*(1 if key[-1]=="C" else -1)
            spread_sum=((la-lb)+(ha-hb))/2
            findings.append({"kind":"monotonicity","key":key,"strikes":[lo,hi],"crossable":violation>1e-10,"mid_residual_in_half_spreads":mid_delta/spread_sum if spread_sum else None})
        for (lo,(lb,la)),(mid,(mb,ma)),(hi,(hb,ha)) in zip(rows,rows[1:],rows[2:]):
            w=(hi-mid)/(hi-lo)
            excess=mb-(w*la+(1-w)*ha)
            resid=(mb+ma-w*(lb+la)-(1-w)*(hb+ha))/2
            width=((ma-mb)+w*(la-lb)+(1-w)*(ha-hb))/2
            findings.append({"kind":"convexity","key":key,"strikes":[lo,mid,hi],"crossable":excess>1e-10,"mid_residual_in_half_spreads":resid/width if width else None})
    return {"groups":len(groups),"checks":len(findings),"flags":sum(r["crossable"] for r in findings),"detail":findings}

def test():
    row=lambda k,b,a:dict(symbol="TEST",quote_time="test",expiration="test",side="C",strike=k,bid=b,ask=a)
    data=[row(90,11,12),row(100,9,9.1),row(110,1,2)]
    d=audit(data)
    assert d["checks"]==3 and d["flags"]==1

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("csv",nargs="?"); p.add_argument("--test",action="store_true"); args=p.parse_args()
    if args.test: test(); print("Passed: three strike checks and bid/ask-aware violation.")
    elif args.csv:
        with open(args.csv,newline="",encoding="utf-8-sig") as f: print(json.dumps(audit(csv.DictReader(f)),indent=2))
    else: p.error("Provide a permitted normalized quote CSV or --test")
