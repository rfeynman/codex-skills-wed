from finalists import *
def inspect(d,s,n):
    res=measure(d,n)
    print(d.name,res,flush=True)
    g=probes(d,s)
    print(d.name,'SF7', [round(g[i][0],3) for i in [1,3,7,9,11,15]],flush=True)
    return dict(name=d.name,**res,opening=max(g[1][0],g[9][0]),wall=max(g[3][0],g[11][0]),lip=max(g[7][0],g[15][0]))
def explore():
    from time import sleep
    todo=set(range(len(choices)))
    rows=[]
    for retry in range(160):
        files=list(csv.DictReader((base/'matched'/'scan.csv').open()))
        ids=[int(q['case'][1:]) for q in files if q['peak'] and int(q['case'][1:]) in todo]
        for k in ids:
            d=base/'matched'/f'c{k:03d}'
            if not (d/'field_peaks.csv').exists():rows.append(inspect(d,choices[k],160))
            todo.remove(k)
        if len(files)==len(choices):break
        sleep(3)
if __name__=='__main__':explore()
