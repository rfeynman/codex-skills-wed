"""Interpolated fields at both ends of a solved model. All lengths in inches."""
from solve import *
from superfish import write_grids,read_grids
def maps(d):
    yield from read_grids(d/'OUTSF7.TXT','in')
def probes(d,s,full=True):
    if (d/'OUTSF7.TXT').exists():raise FileExistsError('Use a new folder for SF7')
    pts=list(samples(d/'TANK.SFO'))
    def near(p,span=.04,n=320):
        r,z=p[1:3]
        return (r-span,z-span,r+span,z+span,n,n)
    def side(upper):
        a=[p for p in pts if (p[2]>H/2)==upper]
        c,y,ang,u,v,t,i,j=s.layout()
        # Region predicates use folded axial coordinates only for selection.
        lip=max(p for p in a if p[1]>2.0 and p[4]>v+s.lip*sind(t)-.003 and p[1]<2.9 and p[3]>590)
        rim=max(p for p in a if .45<p[1]<2 and D+.05<p[4]<2.9 and p[3]>590)
        flank=max(p for p in a if p[1]>2 and p[1]<3 and p[4]<s.z and p[3]>590)
        def flip(grid):
            r,z,r2,z2,n,m=grid
            return (r,H-z2,r2,H-z,n,m) if upper else grid
        return [('opening',near(rim)),('inside',flip((.125,3.12,.6,3.2499,95,26))),
                ('outer',near(flank,.055,440)),('buried',flip((.31,.1,.61,.7,60,120))),
                ('sleeve',flip((.19,.72501,.39,.82501,200,100))),
                ('joint',flip((.20,3.200,.30,3.24999,100,50))),
                ('return',near(lip)),('back',flip((.31,.00001,.41,.09999,100,100)))]
    probes=[('full',(0,0,6,25,300,1250))]+side(False)+side(True)
    for off in [.001,.002]:
        r=.25+off;z=D+off
        probes.extend([('lower_face', (r,z,4.525-off,z+.002,1709,2)),
                       ('lower_stem', (r,z,r+.002,Z-off,2,1009)),
                       ('upper_face', (r,H-z-.002,4.525-off,H-z,1709,2)),
                       ('upper_stem', (r,H-Z+off,r+.002,H-z,2,1009))])
    if not full:probes=probes[:17]
    write_grids(d/'tank.IN7',[g for _,g in probes])
    run(d,'sf7','tank.IN7','tank.T35')
    peaks=[(0,)]*len(probes)
    counts=[0]*len(probes)
    traces=[[] for _ in range(8)]
    for k,r,z,er,ez,e,v in maps(d):
        peaks[k]=max(peaks[k],(e/1000,r,z,v))
        counts[k]+=1
        if k>=17:
            l=k-17
            off=.001 if l<4 else .002
            if abs((min(z,H-z)-D if l%2==0 else r-.25)-off)<.0001:
                traces[l].append([r,z,e/1000,v/1000,er/1000,ez/1000])
    assert counts==[(g[-2]+1)*(g[-1]+1) for _,g in probes],counts
    with (d/'field_peaks.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('grid points peak_kVcm r_in z_in potential_V feature'.split())
        for i,(p,count) in enumerate(zip(peaks,counts)):w.writerow([i+1,count,*p,probes[i][0]])
    if full:
        for l in [0,4]:
            with (d/('gas.csv' if not l else 'gas_002.csv')).open('w',newline='') as f:
                w=csv.writer(f);w.writerow('trace distance_in r_in z_in E_kVcm V_kV Er_kVcm Ez_kVcm'.split())
                for k,rows in enumerate(traces[l:l+4]):
                    assert len(rows)==[1710,1010][k%2],(k,len(rows))
                    if k==3:rows.reverse()
                    for row in rows:w.writerow([k,round(math.dist(rows[0][:2],row[:2]),7),*row])
    return peaks
