"""Verify the bundled inputs and separate live measurements from reference data."""
import csv
import json
import shutil
import sys
from electrodes import worst_cases
from probe import base, Shape, make, solve, measure, write_geometry, probes


def read(name):
    with (base/name).open(newline="") as f:
        return list(csv.DictReader(f))


def write(name,rows):
    with (base/name).open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def rank(rows,filename):
    final = [dict(x,candidate=x["case"][0]) for x in rows
             if x["stage"]=="extra" and x["case"]!="offset180"]
    if {x["candidate"] for x in final} != set("abcd"):
        raise ValueError("Missing finalists")
    ranked = worst_cases(final, {"160","180"}, ["peak"])
    write(filename,ranked)
    print("Lowest two-mesh maximum among the four finalists",ranked[0])
    return ranked[0]


def main(mode):
    s=Shape(**json.loads((base/"selected.json").read_text()))
    expected=(base/"selected.am").read_text()
    if make(s,160)!=expected:
        raise ValueError("AM does not reproduce the fixed example")
    ref=read("history.csv")
    if mode=="check":
        write_geometry(s,base/"geometry_check")
        (base/"geometry_check"/"tank.am").write_text(make(s,160),encoding="ascii")
        first=rank(ref,"historical_ranking.csv")
        assert first["candidate"]=="c" and abs(first["worst"]-195.13)<1e-6
        assert len(ref)==161 and sum(bool(x["error"]) for x in ref)==1
        return
    target=base/"recommended"
    if mode=="selected":
        live=solve(target,s,160)
        probes(target,s)
        write_geometry(s,target)
        shutil.copyfile(base/"selected.json",target/"shape.json")
        shutil.copyfile(target/"field_peaks.csv",base/"field_peaks.csv")
        shutil.copyfile(base/"positions.csv",base/"surfaces/position_summary.csv")
        for x in ref:
            x["source"]="archived"
            if x["stage"]=="extra" and x["case"]=="c160":
                x.update(live,source="local")
        write("scan.csv",ref)
        origin="Local 03 spherical 160 solve. Other cases and the position sweep use archived results."
    elif mode=="full":
        live=measure(target,160)
        origin="Local sweep and position study. The 180 comparison uses boundary samples only."
    else:
        raise ValueError(mode)
    rows=read("scan.csv")
    first=rank(rows,"ranking.csv")
    if first["candidate"]!="c":
        raise ValueError("Ranking changed. Review the local sweep before publishing the example.")
    assert (target/"tank.am").read_text()==expected
    assert abs(live["peak"]-194.99)<0.1, "Check the installed solver and mesh against the example"
    assert (base/"surfaces/position_summary.csv").is_file()
    (base/"source.txt").write_text(origin+"\n")
    print(origin,live,flush=True)
    from section import draw
    draw()


if __name__=="__main__":
    main(sys.argv[1])
