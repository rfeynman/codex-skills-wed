from finalists import *
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
def trial(item):
    name,s,n=item; d=base/'checks'/name
    try:
        r=solve(d,s,n)
        if n==180:
            return dict(name=name,n=n,**asdict(s),gap=s.check()['plate_gap'],**r)
        g=probes(d,s)
        print(name,r['peak'],max(g[i][0] for i in [1,3,5,7,9,11,13,15]),flush=True)
        return dict(name=name,n=n,**asdict(s),gap=s.check()['plate_gap'],**r)
    except Exception as ex:
        print(name,repr(ex),flush=True)
        (d/'error.log').write_text(traceback.format_exc())
        return dict(name=name,n=n,**(asdict(s) if s else {}),error=repr(ex))
if __name__=='__main__':
    s=choices[0]
    jobs=[('mesh180',s,180),('mesh120',s,120)]
    jobs+=[(name,replace(s,z=s.z+delta),160) for name,delta in [('minus05',-.05),('minus02',-.02),('plus02',.02),('plus05',.05)]]
    with ThreadPoolExecutor(int(os.environ.get("HV_WORKERS",1))) as pool:
        rows=list(pool.map(trial,jobs))
    with (base/'checks'/'cases.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        w.writeheader();w.writerows(rows)
