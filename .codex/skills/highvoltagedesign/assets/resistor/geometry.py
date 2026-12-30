"""Axis-centered spherical shells. Geometry only. All lengths are inches."""
from dataclasses import dataclass,asdict
from pathlib import Path
import math,re,csv,json
base=Path(__file__).resolve().parent
original=base/'baseline.am'
H=25.; D=.725; Z=3.25; T=.125; half=T/2
sind=lambda a: math.sin(math.radians(a))
cosd=lambda a: math.cos(math.radians(a))
acosd=lambda v: math.degrees(math.acos(v))
from electrodes import polar, am_loop, check_loop
if not __debug__:
    raise RuntimeError('Enable assertions for the example. Remove -O and PYTHONOPTIMIZE.')
@dataclass(frozen=True)
class Shape:
    R:float=2.448
    z:float=3.31
    lip:float=.15
    bore:float=.51
    roll:float=.2
    end:float=100.
    throat:float=2.
    def layout(self):
        R,z,b,h,w,e=self.R,self.z,self.lip,self.bore,self.roll,self.end
        assert T<b and T<w and self.throat>=2. and h>=.5 and 90<=e<160 and R<4.6
        c=h+w
        a=-acosd(c/(R-w))
        y=z+(R-w)*sind(a)
        u=self.throat+half-(b-half)*cosd(e)
        t=acosd(u/(R-b))
        v=z+(R-b)*sind(t)
        i,j=polar(u,v,b-half,e)
        assert abs(i-half-self.throat)<1e-9
        assert y-w>D and y+half<Z and v> Z and j+half<H/2
        assert h+2*w<1.9 and R-T-math.hypot(1.9,max(z-Z,0))>=.1-1e-9
        assert t<e and e-t<=90 and 0<t<90
        return (c,y,a,u,v,t,i,j)
    def arcs(self):
        c,y,a,u,v,t,i,j=self.layout()
        R,z,b,w,e=self.R,self.z,self.lip,self.roll,self.end
        # (center r, center z, radius, start angle, end angle), from +r toward +z
        return [(0,z,R,a,0),(0,z,R,0,t),(u,v,b,t,e),
                (i,j,half,e,e+90),(i,j,half,e+90,e+180),
                (u,v,b-T,e,t),(0,z,R-T,t,0),(0,z,R-T,0,a),
                (c,y,w-T,a,(a-180)/2),(c,y,w-T,(a-180)/2,-180),
                (c-w+half,y,half,0,90),(c-w+half,y,half,90,180),
                (c,y,w,-180,(a-180)/2),(c,y,w,(a-180)/2,a)]
    def profile(self,flip=False):
        return am_loop(self.arcs(), H if flip else None)
    def check(self):
        pieces=self.arcs()
        check_loop(pieces)
        c,y,a,u,v,t,i,j=self.layout()
        for k in (0,1,6,7):assert pieces[k][:2]==(0,self.z)
        assert abs((self.R-T)-pieces[6][2])<1e-9
        pts=read_profiles(self.profile(False))[0]
        for r,z in pts:
            assert math.hypot(max(0,r-1.9),max(0,Z-z))>=.1-1e-8
            assert r>=.5-1e-8 and D<z<H/2
        return dict(**asdict(self),ID=2*(self.R-T),OD=2*self.R,top_z=H-self.z,plate_gap=y-self.roll-D,
                    sleeve_gap=self.bore-.25,rod_gap=self.throat-1.9,tank_gap=4.60-self.R,
                    start_angle=a,return_angle=t,z_min=y-self.roll,z_max=v+self.lip)
def read_profiles(text):
    regions=[]
    for line in text.upper().splitlines():
        if line.startswith('&REG'):regions.append([])
        if not line.startswith('&PO '):continue
        if not regions:regions.append([])
        p=regions[-1]
        d={k:float(n) for k,n in re.findall(r'(\w+)\s*=\s*([0-9.-]+)',line)}
        if 'THETA' not in d:p.append((d['X'],d['Y']))
        else:
            r,z,w=d['X0'],d['Y0'],d['R']
            start=math.degrees(math.atan2(p[-1][1]-z,p[-1][0]-r))
            sweep=math.remainder(d['THETA']-start,360)
            assert abs(math.dist((r,z),p[-1])-w)<1e-8 and abs(sweep)<=90.0001
            p.extend(polar(r,z,w,start+sweep*j/96) for j in range(1,97))
    assert all(math.dist(p[0],p[-1])<1e-8 for p in regions)
    return regions
def sections(shape):
    p=read_profiles(original.read_text())
    for k in [6,7]:p[k]=read_profiles(shape.profile(k==7))[0]
    for a,b in zip(p[6],p[7]):assert math.dist((a[0],H-a[1]),b)<1e-8
    return p
def write_geometry(s,target):
    info=s.check()
    target.mkdir(parents=True,exist_ok=True)
    (target/'dimensions.json').write_text(json.dumps(info,indent=2)+'\n')
    for name,flip in [('lower',False),('upper',True)]:
        (target/(name+'_shell.inc')).write_text('! Geometry only, append to the corresponding shell region\n'+s.profile(flip)+'\n')
    p=sections(s)
    with (target/'arc_schedule.csv').open('w',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['end','arc','center_r_in','center_z_in','radius_in','start_deg','end_deg'])
        for sign,label in [(1,'lower'),(-1,'upper')]:
            for k,(r,z,rho,a,b) in enumerate(s.arcs(),1):
                w.writerow([label,k,r,z if sign==1 else H-z,rho,a*sign,b*sign])
    return info
if __name__=='__main__':
    print(write_geometry(Shape(),base/'reference'))
