"""Run the 25-inch resistor example in a separate new directory on Windows."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

from superfish import locate


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path,help="new folder outside the skill")
    p.add_argument("--mode",choices=["check","selected","full"],default="check",
                   help="check inputs offline, solve the selected design, or rerun the large study")
    p.add_argument("--lanl",type=Path,help="directory containing the four LANL executables")
    p.add_argument("--workers",type=int,default=1,choices=range(1,9),help="full sweep only")
    a = p.parse_args()
    if sys.version_info < (3,10) or not __debug__:
        p.error("Use Python 3.10+ without -O or PYTHONOPTIMIZE")
    src = Path(__file__).resolve().parent
    dest = a.output.expanduser().resolve()
    if dest.exists() or dest.is_relative_to(src.parent):
        p.error("Choose an unused output directory outside the skill")
    env = dict(os.environ, HV_WORKERS=str(a.workers), PYTHONUTF8="1")
    if a.mode != "check":
        if os.name != "nt":
            p.error("Solving the worked example requires Windows")
        env["SUPERFISH_HOME"] = str(locate(a.lanl))
        import PIL, reportlab, pypdf
        fonts = Path(env.get("WINDIR",r"C:\Windows"))/"Fonts"
        for font in ("arial","arialbd","segoeui","segoeuib"):
            if not (fonts/(font+".ttf")).is_file():
                p.error(f"Required font missing in {fonts}: {font}")
        print("LANL",env["SUPERFISH_HOME"],"Pillow",PIL.__version__,"ReportLab",reportlab.Version,"pypdf",pypdf.__version__)
    shutil.copytree(src.parent/"assets"/"resistor", dest,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for name in ("electrodes","superfish","sfo_trace","compare_limits"):
        shutil.copyfile(src/(name+".py"),dest/(name+".py"))
    def step(script,*args):
        print("Running",script,*args,flush=True)
        subprocess.run([sys.executable,"-B",script,*args],cwd=dest,env=env,check=True)
    step("study.py","check")
    if a.mode == "check":
        print("Verified input and historical ranking only. No solver used.",dest)
        return
    if a.mode == "full":
        for script in ("solve","refine","fine","finalists","check_grids","checks","extra","prepare"):
            step(script+".py")
    step("study.py",a.mode)
    for script in ("surfaces/profiles","geometry_labels","tank_drawing","report","validate"):
        step(script+".py")
    print("Verified outputs in",dest)


if __name__ == "__main__":
    main()
