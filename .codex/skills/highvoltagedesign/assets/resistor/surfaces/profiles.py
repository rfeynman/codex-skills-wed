"""Rebuild the figures and LANL Tablplot input from the 25-inch model's SFO."""
import os
fonts=os.path.join(os.environ.get("WINDIR",r"C:\Windows"),"Fonts")+os.sep
from pathlib import Path
from collections import defaultdict
import math, csv, re
from PIL import Image, ImageDraw, ImageFont
here=Path(__file__).resolve().parent
sfo=here.parent/'recommended'/'TANK.SFO'
import sys
sys.path.insert(0,str(here.parent))
from sfo_trace import parse
unit,segments=parse(sfo)
assert unit=='in'
def trace(groups):
    path=[]; d=0.; bounds=[0.]
    for label,indices in groups:
        for i in indices:
            a=segments[abs(i)][::1 if i>0 else -1]
            assert len(a)>1
            if path:
                assert path[-1][1:9]==a[0],(i,path[-1],a[0])
                a=a[1:]
            for row in a:
                if path:
                    ds=math.dist(row[:2],path[-1][1:3])
                    assert 0<ds<.03,(i,ds)
                    d+=ds
                path.append((d,*row,abs(i),label))
        bounds.append(d)
    return path,bounds
def ball(k):
    return trace([('Opening',[85+k,86+k]),('Outer wall',[73+k,74+k]),('Return',list(range(75+k,79+k))),('Inner wall',[79+k,80+k]),('Inner rim',list(range(81+k,85+k)))])
B,bb=ball(0)
U,ub=ball(14)
M,mb=trace([('Lower feedthrough',range(50,55)),('Lower stem',[55]),('Lower end face',[56,57]),('Resistor',[58,59,60]),('Upper end face',[61,62]),('Upper stem',[63]),('Upper feedthrough',range(64,69))])
A,ab=trace([('Lower insulator',[22,23]),('Lower sleeve',[41]),('Lower end face',[57]),('Resistor',[58,59,60]),('Upper end face',[61]),('Upper sleeve',[-46]),('Upper insulator',[29,30])])
L,_=trace([('Lower sleeve',[41])])
H,_=trace([('Upper sleeve',[46])])
R,_=trace([('Lower stem',[55])])
Q,_=trace([('Upper stem',[-63])])
extra,_=trace([('Lower backside',[-18,-17])])
other,_=trace([('Upper backside',[34,35])])
assert abs(ab[-1]-35.4)<1e-5 and abs(mb[-1]-28.92)<1e-5
assert B[0][1:3]==B[-1][1:3] and U[0][1:3]==U[-1][1:3]
traces={'bottom_ball':B,'top_ball':U,'metal':M,'chamber':A,'bottom_sleeve':L,'top_sleeve':H,'bottom_stem':R,'top_stem':Q,'bottom_back':extra,'top_back':other}

tables=here/'Tablplot'
tables.mkdir(exist_ok=True)
for key,path in traces.items():
    with (here/(key+'.csv')).open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('s_in r_in z_in E_kVcm V_kV Er_kVcm Ez_kVcm K L segment section'.split())
        w.writerows([[f'{p[0]:.8f}',*['%.9g'%v for v in p[1:7]],*p[7:]] for p in path])
    for field,n in [('E',2),('V',3)]:
        titles=['Path','E','V','R','Z','Er','Ez']
        labels=['Path (in)','|E| (kV/cm)','V (kV)','R (in)','Z (in)','Er (kV/cm)','Ez (kV/cm)']
        lines=['Center','Title',key.replace('_',' ').title()+' - '+labels[n-1],'SubTitle','25 in resistor tank, 600 kV - SFO surface samples','NoTimeDate','MarkerSize -0.7','Abscissa 1',f'Ordinate {n}','Titles',*titles,'EndTitles','AxisLabels',*labels,'EndLabels','CurveLabels',*titles,'EndLabels','Data']
        lines+=[' '.join('%.9g'%p[k] for k in [0,3,4,1,2,5,6]) for p in path]
        (tables/(key+'_'+field+'.TBL')).write_text('\n'.join(lines+['EndData','EndFile','']),encoding='ascii')
    print(key,len(path),'points, total inches',round(path[-1][0],5))

S=2
navy='#132c42'; gray='#4b6174'; blue='#006996'; red='#c34b21'; green='#137c6b'; grid='#d8e2e9'
def xy(x,y):return (round(x*S),round(y*S))
def txt(x,y,s,size=18,c=navy,b=False,anchor='lm'):
    font=ImageFont.truetype(fonts+'segoeui'+('b' if b else '')+'.ttf',size*S)
    g.text(xy(x,y),s,font=font,fill=c,anchor=anchor)
def line(x,y,u,v,col=grid,w=1):g.line([xy(x,y),xy(u,v)],fill=col,width=round(w*S))
def box(x,y,u,v,col):g.rectangle([xy(x,y),xy(u,v)],fill=col)
def start(num,title,sub):
    global im,g
    im=Image.new('RGB',xy(1400,900),'white')
    g=ImageDraw.Draw(im)
    txt(54,38,'REV 03   /   SPHERICAL SHELLS     /     600 kV     /     '+('SFO BOUNDARY DATA' if int(num)<5 else 'SF7 GAS SAMPLES' if num=='05' else 'POISSON POSITION SWEEP'),16,blue,True)
    txt(1340,38,num+'   /   06',16,gray,True,'rm')
    txt(54,85,title,33,navy,True)
    txt(55,132,sub,20,gray)
    line(55,160,1340,160)
def finish(name,note):
    line(55,827,1340,827)
    txt(55,860,note,18,gray)
    im.resize((1750,1125),Image.Resampling.LANCZOS).save(here/(name+'.png'))
def legend(x,y,col,label,dash=False):
    for i in range(0,40,12) if dash else [0]:line(x+i,y,x+i+(7 if dash else 40),y,col,3)
    txt(x+51,y,label,17,col,True)
def stroke(pts,col,dash):
    if not dash:g.line(pts,fill=col,width=round(2.65*S),joint='curve');return
    count=0
    for (x,y),(u,v) in zip(pts,pts[1:]):
        length=math.hypot(u-x,v-y)
        step=0
        while step<length:
            t=min(length,step+max(.01,8*S-count%(8*S)))
            if int(count/(8*S))%2==0:
                g.line([(x+(u-x)*a/length,y+(v-y)*a/length) for a in [step,t]],fill=col,width=round(2.1*S))
            count+=t-step
            step=t
def chart(y1,y2,paths,index,xmax,ticks,ymin,ymax,ys,label,bounds=None,parts=None,showx=False,xlabel='Distance along surface  s  (in)',x0=114,x1=1336):
    def X(v):return x0+(x1-x0)*v/xmax
    def Y(v):return y2-(v-ymin)/(ymax-ymin)*(y2-y1)
    if bounds:
        for i,(l,r) in enumerate(zip(bounds,bounds[1:])):
            box(X(l),y1,X(r),y2,('#e8f1f7','#fafcfd','#eef6f1','#f5f8fb')[min(i,len(bounds)-2-i)%4])
            if parts:txt((X(l)+X(r))/2,y1-20,parts[i],16,gray,True,'mm')
            if l>0:line(X(l),y1,X(l),y2,'#acbfce',1)
    for n in ys:
        line(x0,Y(n),x1,Y(n))
        txt(x0-15,Y(n),f'{n:g}',16,gray,False,'rm')
    for n in ticks:
        line(X(n),y1,X(n),y2,'#dce5ec')
        if showx:txt(X(n),y2+19,f'{n:g}',16,gray,False,'mm')
    line(x0,y1,x0,y2,'#8b9eaf');line(x0,y2,x1,y2,'#8b9eaf')
    txt(x0,y1-(55 if parts else 25),label,20,navy,True)
    if showx:txt((x0+x1)/2,y2+53,xlabel,18,navy,True,'mm')
    for path,col,dash in paths:
        pts=[xy(X(p[0]),Y(p[index])) for p in path]
        stroke(pts,col,dash)
    return X,Y
def dot(x,y,col):
    g.ellipse([xy(x-5,y-5),xy(x+5,y+5)],fill=col,outline='white',width=2)
def callout(x,y,u,v,s,c=navy):
    line(x,y,u,v,c,1.2); dot(x,y,c)
    txt(u+(9 if u>x else -9),v,s,17,c,True,'lm' if u>x else 'rm')
def highest(t,feature=None):
    return max([v for v in t if feature is None or v[-1]==feature],key=lambda v:v[3])
side=highest(M,'Resistor')[3]
start('01','Both ball surfaces','Start at the narrowest feedthrough opening. Follow the outside to the resistor, then return along the inside.')
curves=[(B,blue,False),(U,red,True)]
legend(928,189,blue,'Bottom ball');legend(1142,189,red,'Top ball',True)
ticks=[0,1,2,3,4,5,6,7,8,round(ub[-1],3)]
X,Y=chart(246,503,curves,3,ub[-1],ticks,0,225,[0,50,100,150,200],'Electric field magnitude  (kV/cm)',ub,['Rim','Outer wall','Lip','Inner wall','Rim'])
p=highest(B,'Outer wall')
callout(X(p[0]),Y(p[3]),X(2.8),Y(161),f'E   Outer wall   {p[3]:.2f}',blue)
p=highest(B,'Return')
callout(X(p[0]),Y(p[3]),X(5.27),Y(180),f"A   Return   {p[3]:.2f} bottom  /  {highest(U,'Return')[3]:.2f} top")
p=highest(B,'Opening')
callout(X(p[0]),Y(p[3]),X(.6),Y(125),f'B   Roll   {p[3]:.2f} bottom')
txt(X(7),Y(85),'Inside the shell',19,green,True,'mm')
txt(X(7),Y(60),f"Inner wall peak   {max(highest(w,'Inner wall')[3] for w in (B,U)):.3f} kV/cm",17,green,False,'mm')
chart(589,742,curves,4,ub[-1],ticks,599.95,600.05,[599.96,599.98,600,600.02,600.04],'SFO potential  (kV)',ub,showx=True)
finish('balls','Both shells are fixed at 600 kV. The expanded voltage scale shows small numerical deviations in the SFO samples.')

start('02','Chamber-facing surface, end to end','From the lower insulator at ground, across the sleeve and resistor, to the upper insulator at ground.')
ticks=[0,4,8,12,16,20,24,28,32,35.4]
X,Y=chart(246,505,[(A,blue,False)],3,35.4,ticks,0,205,[0,50,100,150,200],'Electric field magnitude  (kV/cm)',ab,['Insulator','Sleeve','Face','Resistor sidewall','Face','Sleeve','Insulator'])
for feature,tx in [('Lower sleeve',5.6),('Upper sleeve',29.9)]:
    p=highest(A,feature)
    callout(X(p[0]),Y(p[3]),X(tx),Y(167),f'{p[3]:.2f}')
txt(X(17.7),Y(161),f'{side:.2f} kV/cm',17,blue,True,'mm')
chart(580,742,[(A,green,False)],4,35.4,ticks,0,640,[0,200,400,600],'SFO potential  (kV)',ab,showx=True)
finish('chamber','SFO can sample opposite sides of an insulator boundary. See figure 05 for both ends sampled on the gas side.')

start('03','Metal surface from one feedthrough to the other','Follow the 600 kV conductor from z = 0 to z = 25 in, including both thin rods beneath the dielectric sleeves.')
ticks=[0,3,6,9,12,15,18,21,24,27,28.92]
X,Y=chart(246,505,[(M,blue,False)],3,28.92,ticks,0,500,[0,100,200,300,400,500],'Electric field magnitude  (kV/cm)',mb,['FT','Stem','Face','Resistor sidewall','Face','Stem','FT'])
for feature,tx in [('Lower feedthrough',1.4),('Upper feedthrough',27.55)]:
    p=highest(M,feature)
    callout(X(p[0]),Y(p[3]),X(tx),Y(p[3]-55),f'G   {p[3]:.2f}  ·  buried step')
txt(X(14.46),Y(186),f'H   {side:.2f} kV/cm',17,blue,True,'mm')
chart(580,742,[(M,green,False)],4,28.92,ticks,595,602,[595,596,597,598,599,600,601,602],'SFO potential  (kV)',mb,showx=True)
finish('metal','FT = feedthrough. Sharp step peaks are mesh-sensitive. The voltage spikes are numerical. The entire metal surface is fixed at 600 kV.')

start('04','Thin rods and dielectric sleeves','Distance starts at each insulator face and increases toward the resistor. Both ends are plotted on the same scale.')
legend(535,190,blue,'Bottom sleeve');legend(736,190,red,'Top sleeve',True)
legend(908,190,green,'Bottom rod');legend(1105,190,'#784c99','Top rod',True)
curves=[(L,blue,False),(H,red,True),(R,green,False),(Q,'#784c99',True)]
ticks=[0,.25,.5,.75,1,1.25,1.5,1.75,2,2.25,2.525]
X,Y=chart(234,497,curves,3,2.525,ticks,0,205,[0,50,100,150,200],'Electric field magnitude  (kV/cm)')
p=highest(L+H)
callout(X(p[0]),Y(p[3]),X(.18),Y(172),f'C   Sleeve peak   {p[3]:.2f} kV/cm',blue)
txt(X(1.65),Y(110),'Metal radius  0.125 in',18,green,True)
txt(X(1.65),Y(87),'Sleeve radius  0.250 in',18,blue,True)
chart(581,742,curves,4,2.525,ticks,580,602,[580,585,590,595,600],'SFO potential  (kV)',showx=True,xlabel='Distance from the insulator face  (in)')
finish('sleeves',f'At the resistor, the sleeve reaches 600 kV. The local field at the shielded junction D is {1000*max(L[-1][3],H[-1][3]):.3f} V/cm.')

def probes(folder):
    rows=defaultdict(list)
    with (here.parent/'recommended'/'gas.csv').open() as f:
        for row in list(csv.reader(f))[1:]:
            rows[int(row[0])].append(tuple(map(float,row[1:])))
    return rows
p=probes('nominal')
start('05','Gas-side traces at both ends','SF7 samples 0.001 in into the gas. Both traces start near the sleeve base and follow the indicated surface.')
legend(949,190,blue,'Bottom');legend(1113,190,red,'Top',True)
for j in range(2):
    pair=[(p[j],blue,False),(p[j+2],red,True)]
    x0=114+j*667
    x1=x0+548
    ticks=([0,1,2,3,4,4.273],[0,.5,1,1.5,2,2.523])[j]
    xmax=p[j][-1][0]
    chart(254,498,pair,3,xmax,ticks,0,200,[0,50,100,150,200],['Insulator face    |E|  (kV/cm)','Sleeve    |E|  (kV/cm)'][j],x0=x0,x1=x1)
    chart(575,742,pair,4,xmax,ticks,[0,580][j],[640,602][j],[[0,200,400,600],[580,585,590,595,600]][j],'Potential  (kV)',showx=True,xlabel=['Radial distance toward ground  (in)','Axial distance toward resistor  (in)'][j],x0=x0,x1=x1)
finish('gas_side','The bottom and top traces nearly coincide. Each starts at r = 0.251 in, at z = 0.726 or 24.274 in.')
with (here/'position_summary.csv').open() as f:
    series=[list(map(float,row)) for row in list(csv.reader(f))[1:]]
start('06','Sphere position and peak field','0.160 in opening roll. Zero corresponds to sphere centers at z = 3.515 and 21.485. Positive shifts move both shells inward.')
legend(112,202,blue,'A   Return')
legend(397,202,red,'C   Gas beside sleeve')
legend(765,202,green,'B   Opening roll')
legend(1100,202,'#75418d','E   Outer wall')
X,Y=chart(286,727,[],0,.10,[0,.03,.05,.07,.10],170,215,[170,175,180,185,190,195,200,205,210,215],'SF7 peak |E|  (kV/cm)',showx=False)
for a in series:
    txt(X(a[0]+.05),747,f'{a[0]:+.3f}' if a[0] else '0',17,navy,True,'mm')
txt(725,784,'Axial shift per shell from reference position  (in)',18,navy,True,'mm')
for k,col in [(2,green),(3,blue),(4,red),(5,'#75418d')]:
    pts=[xy(X(p[0]+.05),Y(p[k])) for p in series]
    stroke(pts,col,False)
    for p in series:dot(X(p[0]+.05),Y(p[k]),col)
finish('position','Samples use matched 160-interval end meshes. The gas trace is 0.001 in outside the sleeve. See the report for boundary peaks.')
for name,path in traces.items():
    for field in ['E','V']:
        content=(tables/(name+'_'+field+'.TBL')).read_text().splitlines()
        nums=content[content.index('Data')+1:content.index('EndData')]
        assert len(nums)==len(path)
        for line,row in zip(nums,path):
            values=list(map(float,line.split()))
            assert len(values)==7 and all(math.isclose(x,row[k],rel_tol=1e-8) for x,k in zip(values,[0,3,4,1,2,5,6]))
print('Validated all TBL rows against the SFO traces')


