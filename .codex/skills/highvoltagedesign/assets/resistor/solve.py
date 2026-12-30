"""Resistor example. Run in a fresh copy created by run_example.py."""
import os
from superfish import run, solve_case
from sfo_trace import parse
from geometry import *
from concurrent.futures import ThreadPoolExecutor,as_completed
import subprocess,sys,tempfile,shutil,traceback
from itertools import product
def shape(R,g,lip,h=.51,w=.20,end=100):
    return Shape(R,D+g+w+math.sqrt((R-w)**2-(h+w)**2),lip,h,w,end)
def make(s,n):
    text=original.read_text()
    if s:
        s.check()
        blocks=text.split('! Detached shell,')
        original_tail=text[text.index('! 6. Outer Metal'):]
        text=blocks[0].replace('25 in tank with coated stems','25 in tank with concentric spherical shells')
        for k in [0,1]:
            text+=f'! Spherical shell {k+1}, axis centered. Inches\n&REG MAT=0, VOLTAGE=600000.0, IBOUND=-1 &\n'+s.profile(k)+'\n\n'
        text+=original_tail
        assert text.count('X0=0.0000000000')==8
    if n!=160:
        text=text[:text.index('mode=-1')]+f"""mode=-1, EPSILA={1e-9 if n>=100 else 2.e-7},
XREG=3.0,
KREG=-1,{3*n},
KMAX={round(1.5*n)},
YREG=6.0,19.0,
LREG=-1,{6*n},{round(13*n/3)},
LMAX={6*n},
"""+text[text.index('&\n! Tank model'):]
    assert text.count('VOLTAGE=600000.0')==3 and 'epsilon=8.4 &' in text and 'epsilon=4 &' in text
    return text
def samples(f):
    unit, seg = parse(f)
    if unit != 'in':raise ValueError('Expected inches')
    for k,rows in seg.items():
        for r,y,e,v,er,ez,i,j in rows:
            yield e,r,y,v,min(y,H-y),k
def measure(d,n):
    log=(d/'OUTPOI.TXT').read_text(encoding='latin1')
    residual=float(re.findall(r'RESIDA\s+(\S+)',log)[-1])
    assert residual<=(1e-9 if n>=100 else 2.e-7),'residual'
    pts=list(samples(d/'tank.sfo'))
    ensure=[min(pts,key=lambda p:math.dist(p[1:3],q)) for q in [(.125,2),(.125,23),(1.9,12.5),(.25,3.25),(.25,21.75),(4.6,12.5)]]
    assert all(abs(p[3]-600)<1.0 for p in ensure[:-1]) and abs(ensure[-1][3])<1,'potentials'
    def peak(c):return max(p for p in pts if c(*p[1:5]))
    pk=peak(lambda r,y,v,z:z>=D-1e-6)
    gg=max(pts)
    out=dict(peak=pk[0],peak_r=pk[1],z_peak=pk[2],segment=pk[-1],global_peak=gg[0],global_r=gg[1],global_z=gg[2],residual=residual)
    for key,cond in dict(outer=lambda r,y,v,z:r>=2 and z>D,
            rim=lambda r,y,v,z:.45<r<2 and D+.05<z<2.9 and v>590,
            sleeve=lambda r,y,v,z:abs(r-.25)<.0001 and D<=z<=Z,
            face=lambda r,y,v,z:abs(z-D)<.0001,
            joint=lambda r,y,v,z:abs(r-.25)<.0001 and abs(z-Z)<.0001,
            vicinity=lambda r,y,v,z:abs(r-.25)<.05001 and abs(z-Z)<.05001,
            backside=lambda r,y,v,z:abs(z-.1)<.0001 and abs(r-.31)<.0001).items():
        p=peak(cond)
        out[key]=p[0]
    return out
def solve(d,s,n):
    solve_case(d,make(s,n),1e-9 if n>=100 else 2e-7,stem='tank')
    return measure(d,n)
def batch(tag,jobs,keep=False):
    folder=base/tag
    folder.mkdir()
    def one(job):
        k,(s,n)=job
        name=f'c{k:03d}'
        row=dict(case=name,mesh=n,**(asdict(s) if s else {}))
        try:
            if s:row['gap']=s.check()['plate_gap']
            with tempfile.TemporaryDirectory(prefix='sphere03_') as temp:
                d=folder/name if keep else Path(temp)/name
                row.update(solve(d,s,n))
                if not keep:shutil.copyfile(d/'tank.am',folder/(name+'.am'))
        except Exception as ex:
            row['error']=repr(ex)
            (folder/(name+'.log')).write_text(traceback.format_exc())
        return row
    cols='case mesh R z lip bore roll end throat gap peak peak_r z_peak segment global_peak global_r global_z residual outer rim sleeve face joint vicinity backside error'.split()
    with (folder/'scan.csv').open('w',newline='') as f,ThreadPoolExecutor(int(os.environ.get("HV_WORKERS",1))) as pool:
        wr=csv.DictWriter(f,fieldnames=cols)
        wr.writeheader()
        for future in as_completed([pool.submit(one,x) for x in enumerate(jobs)]):
            row=future.result()
            wr.writerow(row);f.flush()
            print(row['case'],row.get('peak'),row.get('error',''),flush=True)
def coarse():
    jobs=[(None,50),(Shape(),50)]
    for R,g,b in product([2.32,2.38,2.41,2.448,2.50,2.56,2.62],[.29,.39,.49],[.15,.19,.23,.27]):
        s=shape(R,g,b)
        try:s.layout()
        except (AssertionError,ValueError):continue
        jobs.append((s,50))
    batch('coarse',jobs)
if __name__=='__main__':coarse()
