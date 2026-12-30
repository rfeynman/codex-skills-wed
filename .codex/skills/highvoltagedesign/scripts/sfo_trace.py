"""List or join ordered, signed SFO boundary segments. Python 3.10+."""
import argparse, csv, math, re, sys
from pathlib import Path


def parse(path):
    text = path.read_text(encoding="latin1")
    chunks = re.split(r"(?im)^\s*Fields on segment\s+(\d+)\.", text)
    segments = {}
    unit = None
    for key, block in zip(chunks[1::2], chunks[2::2]):
        key = int(key)
        head = re.search(r"K\s+L\s+R\s+Z\s+Er\s+Ez\s+\|E\|\s+V\s+([^\n]+)", block)
        if not head or key in segments:
            raise ValueError(f"unsupported or duplicate segment {key}")
        u = head[1].split()
        if len(u) != 6 or u[0] != u[1] or u[0] not in ("(in)", "(cm)", "(mm)") or u[2:] != ["(V/cm)"]*3+["(V)"]:
            raise ValueError(f"check units in segment {key}: {u}")
        if unit and unit != u[0]:
            raise ValueError("mixed coordinate units")
        unit = u[0]
        rows = segments[key] = []
        for line in block[head.end():].splitlines():
            p = line.split()
            if not p:
                continue
            if set(line.strip()) == {"-"}:
                break
            if len(p) != 8 or not all(k.isdigit() for k in p[:2]):
                raise ValueError(f"malformed SFO data in segment {key}: {line}")
            r,z,er,ez,e,v = [float(k.upper().replace("D","E")) for k in p[2:]]
            if not all(map(math.isfinite,(r,z,er,ez,e,v))) or e < 0:
                raise ValueError(f"invalid values in segment {key}")
            rows.append((r,z,e/1000,v/1000,er/1000,ez/1000,int(p[0]),int(p[1])))
        endpoints = re.search(r"K,L\s*=\s*(\d+),\s*(\d+)\s+to\s+(\d+),\s*(\d+)",block)
        if len(rows)<2 or not endpoints or tuple(map(int,endpoints.groups())) != rows[0][-2:]+rows[-1][-2:]:
            raise ValueError(f"verify endpoints and completeness of segment {key}")
    if not segments:
        raise ValueError("no axisymmetric SFO boundary segments found")
    return unit[1:-1], segments


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sfo", type=Path)
    p.add_argument("--segments", help="ordered IDs, e.g. --segments=2,3,-7 to reverse segment 7")
    p.add_argument("--out", type=Path, help="new CSV file, otherwise stdout")
    p.add_argument("--max-step", type=float, help="maximum allowed sample spacing in input length units")
    a = p.parse_args()
    unit, seg = parse(a.sfo)
    if a.max_step is not None and not (math.isfinite(a.max_step) and a.max_step>0):
        p.error("max-step must be positive and finite")
    if not a.segments:
        table = [["segment","points",f"start_r_{unit}",f"start_z_{unit}",f"end_r_{unit}",f"end_z_{unit}","min_kV","max_kV","peak_kVcm"]]
        for k,rows in seg.items():
            v = [x[3] for x in rows]
            table.append([k,len(rows),*rows[0][:2],*rows[-1][:2],min(v),max(v),max(x[2] for x in rows)])
    else:
        table = [[f"s_{unit}",f"r_{unit}",f"z_{unit}","E_kVcm","V_kV","Er_kVcm","Ez_kVcm","K","L","segment"]]
        last = None
        distance = 0.
        for k in map(int,a.segments.split(",")):
            if abs(k) not in seg:
                p.error(f"missing segment {k}")
            rows = seg[abs(k)][::1 if k>0 else -1]
            if last is not None:
                if rows[0] != last:
                    p.error(f"segment {k} has a discontinuous join or a different field side. Check direction or split traces.")
                rows = rows[1:]
            for row in rows:
                if last is not None:
                    ds = math.dist(row[:2],last[:2])
                    if ds<=0 or (a.max_step and ds>a.max_step):
                        p.error(f"check sample spacing {ds} {unit} in segment {k}")
                    distance += ds
                table.append([f"{distance:.10f}",*row,abs(k)])
                last = row
    if a.out:
        with a.out.open("x",newline="",encoding="utf-8") as stream:
            csv.writer(stream).writerows(table)
    else:
        csv.writer(sys.stdout,lineterminator="\n").writerows(table)


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc))
