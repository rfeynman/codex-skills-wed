"""Checked Windows LANL electrostatic case runner. No model-specific material defaults."""
import math
import os
from pathlib import Path
import re
import subprocess

PROGRAMS = ("automesh", "poisson", "sfo", "sf7")


def locate(folder=None):
    folder = Path(folder or os.environ.get("SUPERFISH_HOME") or r"C:\LANL").expanduser().resolve()
    missing = [name for name in PROGRAMS if not (folder / (name + ".exe")).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing {', '.join(missing)} in {folder}. Set SUPERFISH_HOME to the executable directory.")
    return folder


def run(directory, program, *args, timeout=480):
    name = program.lower()
    if name not in PROGRAMS:
        raise ValueError(program)
    directory = Path(directory).resolve()
    exe = locate() / (name + ".exe")
    with (directory / (name + ".log")).open("wb") as log:
        subprocess.run([str(exe), *args], cwd=directory, timeout=timeout, check=True,
                       stdout=log, stderr=subprocess.STDOUT,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def solve_case(directory, am_text, eps, stem="case", timeout=480):
    """Solve in a new folder. Require caller's residual target and validated AM text."""
    if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,31}", stem) or not (math.isfinite(eps) and eps > 0):
        raise ValueError("Check case stem and residual target")
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=False)
    am, t35 = stem + ".am", stem + ".T35"
    (d / am).write_text(am_text, encoding="ascii")
    run(d, "automesh", am, timeout=timeout)
    log = (d / "OUTAUT.TXT").read_text(encoding="latin1")
    warnings = re.findall(r"\bWarning\s+\d+", log, re.I)
    if warnings or not (d / t35).stat().st_size:
        raise ValueError(f"Inspect OUTAUT.TXT before continuing. {warnings[:4]}")
    run(d, "poisson", t35, timeout=timeout)
    log = (d / "OUTPOI.TXT").read_text(encoding="latin1")
    values = re.findall(r"RESIDA\s+(\S+)", log, re.I)
    if not values:
        raise ValueError("Missing final RESIDA in OUTPOI.TXT")
    residual = float(values[-1].upper().replace("D", "E"))
    if not 0 <= residual <= eps:
        raise ValueError(f"Final residual {residual} exceeds target {eps}")
    run(d, "sfo", t35, timeout=timeout)
    if not (d / (stem + ".SFO")).stat().st_size:
        raise ValueError("Empty SFO output")
    return residual


def write_grids(path, grids):
    """Create an IN7 from (r1,z1,r2,z2,nr,nz) rectangles in model units."""
    blocks = []
    for r, z, r2, z2, n, m in grids:
        if not (all(map(math.isfinite, (r,z,r2,z2))) and 0 <= r < r2 and z < z2
                and all(type(x) is int and x > 0 for x in (n,m))):
            raise ValueError("Invalid axisymmetric grid bounds or counts")
        blocks.append(f"Grid\n{r:.12g} {z:.12g} {r2:.12g} {z2:.12g}\n{n} {m}\n")
    if not blocks:
        raise ValueError("No grids requested")
    with Path(path).open("x", encoding="ascii") as f:
        f.write("".join(blocks) + "End\n")


def read_grids(path, unit):
    """Yield grid index (zero-based), r,z,Er,Ez,|E|,V in model units, V/cm and V.
    Consume the iterator completely to check counts. Inspect returned bounds for clipping.
    """
    k = -1
    count = expected = 0
    active = False
    with Path(path).open(encoding="latin1") as stream:
        for line in stream:
            if "Electric fields for a rectangular area" in line:
                if k >= 0 and (not active or count != expected):
                    raise ValueError(f"Incomplete SF7 grid {k}")
                k += 1
                count = expected = 0
                active = False
            elif k >= 0 and "R and Z increments:" in line:
                n,m = map(int, line.split()[-2:])
                expected = (n+1)*(m+1)
            elif k >= 0 and "(V/cm)" in line:
                if line.split() != [f"({unit})"]*2 + ["(V/cm)"]*3 + ["(V)"]:
                    raise ValueError(f"Unexpected SF7 units in grid {k}")
                active = True
            elif active and line.strip() and line.lstrip()[0] in "+-.0123456789*":
                values = tuple(map(float, line.upper().replace("D","E").split()))
                if len(values) != 6 or not all(map(math.isfinite, values)) or values[4] < 0:
                    raise ValueError(f"Bad SF7 sample in grid {k}")
                count += 1
                yield k, *values
    if not active or not expected or count != expected:
        raise ValueError("Missing or incomplete SF7 output")
