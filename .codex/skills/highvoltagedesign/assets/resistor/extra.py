from checks import *
if __name__=='__main__':
    jobs=[('offset180',None,180)]
    for key,z,w in [('a',3.5075,.16),('b',3.505,.15),('c',3.5,.14),('d',3.495,.14)]:
        for n in (180,160):
            jobs.append((key+str(n),Shape(2.475,z,.15,.51,w,90),n))
    def run_job(item):
        name,s,n=item
        if s is not None:return trial(item)
        d=base/'checks'/name
        return dict(name=name,n=n,**solve(d,None,n))
    with ThreadPoolExecutor(int(os.environ.get("HV_WORKERS",1))) as pool:
        rows=list(pool.map(run_job,jobs))
    with (base/'checks'/'extra.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        w.writeheader();w.writerows(rows)
