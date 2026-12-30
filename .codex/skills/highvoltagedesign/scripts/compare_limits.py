"""Screen nonnegative peak field magnitudes against project criteria. Python 3.10+."""
import argparse, csv, math, sys
from pathlib import Path


def read(path, fields):
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or len(set(reader.fieldnames))!=len(reader.fieldnames) or not set(fields)<=set(reader.fieldnames):
            raise ValueError(f"{path} must have distinct headers including {fields}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"malformed row in {path} line {reader.line_num}")
            yield [row[k].strip() for k in fields]


def value(s, limit=False):
    if not s:
        return None
    x=float(s)
    if not math.isfinite(x) or x<0 or (limit and x==0):
        raise ValueError(f"invalid field or limit {s}")
    return x


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("limits",type=Path)
    p.add_argument("peaks",type=Path)
    p.add_argument("--strict",action="store_true",help="require field strictly below the limit")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    limits={}
    cases={}
    for name,s in read(a.limits,["criterion","limit_kVcm"]):
        if not name or name in limits:
            raise ValueError(f"empty or duplicate criterion {name!r}")
        limits[name]=value(s,True)
    for case,name,s in read(a.peaks,["case","criterion","peak_kVcm"]):
        data=cases.setdefault(case,{})
        if not case or name not in limits or name in data:
            raise ValueError(f"invalid case, duplicate row or unknown criterion {case!r} {name!r}")
        data[name]=value(s)
    if not cases or not limits:
        raise ValueError("supply cases and criteria")
    table=[["case","screen","F","controlling","missing","violations"]+
           [k+suffix for k in limits for suffix in ("_utilization","_margin_kVcm")]]
    for case,data in cases.items():
        u={}
        missing=[]
        violations=[]
        detail=[]
        for k,lim in limits.items():
            peak=data.get(k)
            if lim is None or peak is None:
                missing.append(k)
                detail.extend(["",""])
                continue
            u[k]=peak/lim
            if not math.isfinite(u[k]):
                raise ValueError("check magnitude and units")
            if peak>lim or (a.strict and peak==lim):
                violations.append(k)
            detail.extend([u[k],lim-peak])
        status="exceeds" if violations else "incomplete" if missing else "within"
        score="" if missing else max(u.values())
        controlling="" if missing else " | ".join(k for k in u if u[k]==score)
        table.append([case,status,score,controlling," | ".join(missing)," | ".join(violations),*detail])
    if a.out:
        with a.out.open("x",newline="",encoding="utf-8") as out:
            csv.writer(out).writerows(table)
    else:
        csv.writer(sys.stdout,lineterminator="\n").writerows(table)


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc))
