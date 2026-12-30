"""Create field-location and surface-path plates for the 25 in model from its AM and sampled traces."""
import os
fonts=os.path.join(os.environ.get("WINDIR",r"C:\Windows"),"Fonts")+os.sep
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,math
from functools import lru_cache
from section import sections
root=Path(__file__).resolve().parent
geo=sections()
def read(name):
    with (root/name).open() as f:return list(csv.DictReader(f))
def profile(n):return read('surfaces/'+n+'.csv')
def rz(p):return float(p['r_in']),float(p['z_in'])
def E(p):return float(p.get('E_kVcm',p.get('peak_kVcm')))
def coords(path):return list(map(rz,path))
def peak(path):return max(path,key=E)
def nearest(path,s):return min(path,key=lambda p:abs(float(p['s_in'])-s))
ball=[profile(x+'_ball') for x in ('bottom','top')]
metal=profile('metal')
ch=profile('chamber')
stems=[profile(x+'_stem') for x in ('bottom','top')]
sleeves=[profile(x+'_sleeve') for x in ('bottom','top')]
gas=read('recommended/gas.csv')
sf=read('field_peaks.csv')
plate=[[p for p in path if rz(p)[0]<2 and p['section'] in ['Opening','Outer wall']] for path in ball]
lip=[[p for p in path if p['section']=='Return'] for path in ball]
outside=[[p for p in path if p['section']=='Outer wall'] for path in ball]
entries=[
('A','Ball return','SF7',[sf[7],sf[15]]),
('A','Return surface','SFO',[peak(x) for x in lip]),
('B','Plate-facing shell','SFO',[peak(x) for x in plate]),
('C','Near the sleeve','SF7',[peak([p for p in gas if p['trace']==n]) for n in ['1','3']]),
('C','Sleeve surface','SFO',[peak(x) for x in sleeves]),
('D','Shielded junction','SFO',[x[-1] for x in sleeves]),
('E','Outer wall','SFO',[peak(x) for x in outside]),
('F','Thin metal rod','SFO',[peak(x) for x in stems]),
('G','Buried step','SF7',[sf[4],sf[12]]),
('G','Buried step','SFO',[peak([p for p in metal if p['section']==n+' feedthrough']) for n in ('Lower','Upper')]),
('H','Resistor sidewall','SFO',[peak([p for p in metal if p['section']=='Resistor'])])]
for a,n,k,rows in entries:print(a,n,[(*rz(p),E(p)) for p in rows])
with (root/'geometry_points.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['point','location','source','end','R_in','Z_in','E_kV_per_cm','V_kV','profile_distance_in','SFO_segment'])
    for a,n,k,rows in entries:
        for name,p in zip(['bottom','top'] if len(rows)==2 else ['center'],rows):
            w.writerow([a,n,k,name,*rz(p),E(p),float(p['potential_V'])/1000 if 'potential_V' in p else p['V_kV'],p.get('s_in',''),p.get('segment','')])
S=2
ink='#112e42'; gray='#496477'; rule='#c9d9e1'; bg='#f4f8fa'
rod='#cfdeea';ins='#e4eaf0';shell='#caddf1';coat='#ffdfaa';edge='#879cae'
blue='#1459ae';green='#008369';red='#bf3824';purple='#803aa2';teal='#00788c';gold='#ab5500';dark='#4c6073'
colors=dict(A=red,B=green,C=purple,D=teal,E=blue,F=gold,G=dark,H=teal)
def xy(x,y):return (round(x*S),round(y*S))
@lru_cache(None)
def font(size,bold):return ImageFont.truetype(fonts+'segoeui'+('b' if bold else '')+'.ttf',size*S)
def text(x,y,s,n=21,c=ink,b=False,anchor='lm'):
    g.text(xy(x,y),s,fill=c,font=font(n,b),anchor=anchor)
def line(p,c=rule,w=1):
    g.line([xy(*v) for v in p],fill=c,width=max(1,round(w*S)),joint='curve')
def rect(box,c):g.rectangle([xy(*box[:2]),xy(*box[2:])],fill=c)
def circle(p,r,c,outline=None,w=2):
    x,y=p
    g.ellipse([xy(x-r,y-r),xy(x+r,y+r)],fill=c,outline=outline,width=w*S)
def dot(p,c):circle(p,7,c,'white',2)
def badge(x,y,s,c,size=15):
    circle((x,y),size,c)
    text(x,y-1,s,18,'white',True,'mm')
def arrow(p,q,c,w=3,r=10):
    x,y=q;u=math.atan2(y-p[1],x-p[0])
    line([p,q],c,w)
    g.polygon([xy(x,y),*[xy(x-r*math.cos(u+t),y-r*math.sin(u+t)) for t in [.52,-.52]]],fill=c)
def start(title,sub,i,height):
    global im,g
    im=Image.new('RGB',xy(1620,height),'white')
    g=ImageDraw.Draw(im)
    text(60,45,'25 IN RESISTOR TANK    /    600 kV    /    AXISYMMETRIC SECTION',20,blue,True)
    text(1560,45,f'{i}   /   2',20,gray,True,'rm')
    text(58,102,title,44,ink,True)
    text(60,158,sub,23,gray)
    line([(60,190),(1560,190)],rule,2)
def save(name):
    im.resize((2430,round(im.height*.75)),Image.Resampling.LANCZOS).save(root/(name+'.png'),dpi=(180,180))
def mapper(x,y,scale):
    return lambda r,z:(x+scale*r,y-scale*z)
def drawgeo(f,box):
    global g
    layer=Image.new('RGB',im.size,'#f8fafc')
    main=g;g=ImageDraw.Draw(layer)
    for i,c in [(1,ins),(2,ins),(3,coat),(4,coat),(5,rod),(6,shell),(7,shell),(8,'#94a8b7')]:
        p=[f(*q) for q in geo[i]]
        g.polygon([xy(*v) for v in p],fill=c)
        line(p,edge,1.3)
    g=main
    limits=tuple(round(t*S) for t in box)
    im.paste(layer.crop(limits),limits)
def path(f,pts,c,w=4):
    line([f(*v) for v in coords(pts)],c,w)
def highlight(f,ix=0,w=5):
    path(f,ball[ix],blue,w)
    path(f,plate[ix],green,w+1)
    path(f,lip[ix],red,w+2)
def key(x,y,c,s):
    line([(x,y),(x+42,y)],c,6);text(x+55,y,s,19,ink,True)
def note(p,via,x,y,code,title,detail):
    c=colors[code]
    line([p,*via,(x-19,y)],c,2)
    dot(p,c);badge(x,y,code,c)
    text(x+27,y,title,23,c,True);text(x+27,y+32,detail,20,gray)
def fmt(i):return f'{E(entries[i][3][0]):.2f}'
def main():
    start('Field peaks and evaluated surfaces','Coordinates are in inches. The enlarged view shows the lower end. The table gives the independently sampled values for both ends.',1,1920)
    text(60,234,'Full tank',26,ink,True)
    text(438,234,'Lower end',26,ink,True)
    text(1560,234,'R increases to the right   •   Z increases upward',19,gray,False,'rm')
    line([(400,216),(400,1150)],rule,2)
    f=mapper(115,1093,32)
    drawgeo(f,(115,293,300,1094))
    path(f,metal,gold,2); path(f,ch,teal,2)
    for i in range(2):highlight(f,i,2)
    for z in [0,5,10,15,20,25]:
        x,y=f(0,z);line([(x-9,y),(x,y)],gray,1.5);text(x-17,y,f'{z}',18,gray,False,'rm')
    text(86,276,'Z',19,gray,True)
    for r in [0,2,4]:
        x,y=f(r,0);text(x,y+22,str(r),17,gray,False,'mm')
    text(293,1115,'R',18,gray,True)
    point=f(*rz(entries[-1][3][0]))
    line([point,(294,point[1])],teal,2);dot(point,teal);badge(314,point[1],'H',teal)
    text(285,point[1]+38,'Resistor',18,ink,True)
    text(285,point[1]+64,f'{fmt(10)} kV/cm',18,gray)
    for ix in [0,1]:
        p=f(*rz(entries[0][3][ix]))
        line([p,(294,p[1])],red,1.8);dot(p,red);badge(314,p[1],'A',red)
    f=mapper(488,1093,167)
    drawgeo(f,(488,276,1360,1094))
    for i in range(5):
        x,y=f(i,0)
        text(x,y+24,str(i),18,gray,False,'mm')
        x,y=f(0,i)
        text(x-16,y,str(i),18,gray,False,'rm')
    text(1363,1117,'R',18,gray,True);text(466,284,'Z',18,gray,True)
    highlight(f)
    path(f,[p for p in metal if rz(p)[1]<=4.8],gold,5)
    path(f,[p for p in ch if rz(p)[1]<=4.8],teal,4)
    path(f,sleeves[0],purple,5)
    text(648,340,'Resistor rod',24,ink,True,'mm')
    text(648,377,'R = 1.900',21,gray,False,'mm')
    text(648,412,'600 kV',21,gray,False,'mm')
    text(1148,1020,'End insulator',23,gray,True,'mm')
    text(1148,1052,'Plate face at Z = 0.725',19,gray,False,'mm')
    text(1382,680,'Tank wall',19,gray,True)
    text(1382,710,'0 kV',19,gray)
    def pos(i):return f(*rz(entries[i][3][0]))
    note(pos(0),[(950,289)],1010,289,'A','Ball return peak',f'{fmt(0)} kV/cm   ·   SF7')
    note(pos(6),[(966,485)],997,485,'E','Outer wall peak',f'{fmt(6)} kV/cm   ·   SFO')
    note(pos(2),[(760,892)],928,892,'B','Plate-facing shell peak',f'{fmt(2)} kV/cm   ·   SFO')
    note(pos(5),[(608,569)],648,569,'D','Shielded junction',f'{1000*E(entries[5][3][0]):.3f} V/cm')
    note(pos(7),[(574,704)],610,704,'F','Thin metal rod',f'{fmt(7)} kV/cm')
    note(pos(3),[(622,996)],680,996,'C','Near the sleeve',f'{fmt(3)} kV/cm   ·   SF7')
    note(pos(9),[(599,1056)],680,1056,'G','Buried step','')
    text(860,1056,f'{fmt(9)} kV/cm  ·  SFO',19,gray)
    text(1030,397,'Inner wall',21,blue,True)
    line([(1017,397),(967,397),f(2.30,3.997)],blue,1.6)
    text(1030,428,'Inside the ball',18,gray)
    key(60,1180,blue,'Ball surface')
    key(295,1180,red,'Ball return')
    key(518,1180,green,'Plate-facing shell')
    key(810,1180,purple,'Sleeve')
    key(995,1180,gold,'Metal')
    key(1190,1180,teal,'Chamber-facing path')
    line([(60,1220),(1560,1220)],rule,2)
    text(60,1261,'Peak locations',26,ink,True)
    text(1560,1261,'R and Z in inches    /    |E| in kV/cm',20,gray,False,'rm')
    rect((60,1294,1560,1344),ink)
    for x,s in [(81,'ID'),(143,'Surface or probe'),(478,'Source'),(680,'Lower R'),(838,'Z'),(989,'|E|'),(1204,'Upper R'),(1371,'Z'),(1528,'|E|')]:
        text(x,1319,s,19,'white',True,'lm' if x<600 else 'rm')
    for i,(code,n,k,rows) in enumerate(entries):
        y=1364+39*i
        if i%2==0:rect((60,y-19,1560,y+19),bg)
        text(87,y,code,20,colors[code],True);text(143,y,n,20,ink,True);text(478,y,k,19,gray)
        if len(rows)==1:text(1140,y,'One continuous sidewall',19,gray)
        for j,row in enumerate(rows):
            r,z=rz(row)
            for x,t in zip([(680,838,989),(1204,1371,1528)][j],[f'{r:.5f}',f'{z:.5f}',f'{E(row):.6f}' if code=='D' else f'{E(row):.2f}']):
                text(x,y,t,20,ink,False,'rm')
    line([(1080,1344),(1080,1774)],rule,1)
    line([(60,1783),(1560,1783)],rule,2)
    text(60,1820,'A   SF7 samples the gas beside the curved return. SFO samples the metal boundary. Both maxima occur close to the lip.',20,gray)
    text(60,1857,'C   The gas probe is 0.001 in from the sleeve.    D   Multiply kV/cm by 1,000 for V/cm.    G   The buried corner is mesh-sensitive.',20,gray)
    save('geometry_points')


def pin(p,end,label,c,anchor='lm'):
    x,y=end;line([p,(x,y)],c,1.8);dot(p,c)
    text(x+(8 if anchor=='lm' else -8),y,label,20,c,True,anchor)
def mark(f,seq,s1,s2,col):
    start=f(*rz(nearest(seq,s1)));end=f(*rz(nearest(seq,s2)))
    arrow(start,end,col,4,15)
def horizontal(y,seq,bounds,labels,title,sub,c):
    text(60,y,title,27,c,True)
    text(60,y+40,sub,21,gray)
    f=lambda r,z:(140+z*53,y+396-r*53)
    drawgeo(f,(140,y+95,1466,y+397))
    path(f,seq,c,6)
    for (s,x,dy,side),lab in zip(bounds,labels):
        p=f(*rz(nearest(seq,s)))
        pin(p,(x,y+dy),lab,c,side)
    mark(f,seq,float(seq[-1]['s_in'])/2-1,float(seq[-1]['s_in'])/2,c)
    text(123,y+425,'Bottom  ·  Z = 0',19,gray,True)
    text(1468,y+425,'Top  ·  Z = 25',19,gray,True,'rm')
    text(800,y+425,'Z increases to the right   →',20,gray,True,'mm')
def paths():
    start('How to follow the surface plots','The arrows show increasing distance s in inches. Each plot starts its own distance scale. The two lower diagrams are rotated 90°.',2,1940)
    text(60,237,'Ball surface',27,blue,True)
    text(60,280,'One loop per shell, starting at the bore.',21,gray)
    text(852,237,'Thin rod, sleeve and gas probes',27,purple,True)
    text(852,280,'From the feedthrough toward the resistor.',21,gray)
    line([(805,218),(805,858)],rule,2)
    f=mapper(90,948,130)
    drawgeo(f,(90,310,752,838))
    path(f,ball[0],blue,6)
    path(f,lip[0],red,7)
    path(f,plate[0],green,6)
    ab=[float([q for q in ball[0] if q['section']==n][-1]['s_in']) for n in ['Opening','Outer wall','Return','Inner wall','Inner rim']]
    pin(f(*rz(ball[0][0])),(157,582),f'0 / {ab[4]:.3f}   Bore',blue)
    pin(f(*rz(nearest(ball[0],ab[0]))),(324,806),f'{ab[0]:.3f}   Outer wall starts',green)
    pin(f(*rz(nearest(ball[0],ab[1]))),(475,349),f'{ab[1]:.3f}   Return starts',red)
    pin(f(*rz(nearest(ball[0],ab[2]))),(465,421),f'{ab[2]:.3f}   Inner wall',blue)
    pin(f(*rz(nearest(ball[0],ab[3]))),(387,719),f'{ab[3]:.3f}   Inner rim',blue)
    mark(f,ball[0],2.66,2.85,blue)
    mark(f,ball[0],6.04,6.21,blue)
    text(520,562,'Outer wall  ↑',20,blue,True)
    text(520,597,'Inner wall   ↓',20,blue,True)
    f=mapper(891,955,176)
    drawgeo(f,(891,310,1530,838))
    path(f,stems[0],gold,6)
    path(f,sleeves[0],purple,6)
    line([f(.25,.725),f(3.63,.725)],teal,5)
    mark(f,stems[0],1.35,1.6,gold)
    mark(f,sleeves[0],1.35,1.6,purple)
    arrow(f(2.7,.725),f(3.05,.725),teal,5,16)
    pin(f(.25,3.25),(995,346),'2.525   Junction',teal)
    pin(f(.125,2.81),(995,438),'Rod surface   R = 0.125',gold)
    pin(f(.25,2.25),(1020,516),'Sleeve   R = 0.250',purple)
    pin(f(.25,.725),(1067,784),'0   Sleeve base',purple)
    text(1293,796,'Insulator face   →',19,teal,True)
    rect((1054,561,1489,708),'white')
    text(1070,585,'Gas-side samples',21,ink,True)
    text(1070,623,'R = 0.251 along the sleeve',19,gray)
    text(1070,658,'Z = 0.726 across the lower plate',19,gray)
    text(1070,689,'0.001 in offset, smaller than line width',18,gray)
    line([(60,879),(1560,879)],rule,2)
    horizontal(920,ch,[(0,230,118,'lm'),(4.275,199,195,'lm'),(6.8,407,372,'lm'),(8.45,424,245,'lm'),(26.95,1190,245,'rm'),(28.6,1210,372,'rm'),(31.125,1420,195,'rm'),(35.4,1375,118,'rm')],
        ['0   Ground','4.275   Sleeve','6.80   Junction','8.45   Sidewall','26.95   End face','28.60   Junction','31.125   Plate','35.40   Ground'],
        'Chamber-facing surface   /   35.40 in','Start on the grounded edge of the lower insulator. Follow the sleeve exterior and resistor to the opposite grounded edge.',teal)
    line([(60,1387),(1560,1387)],rule,2)
    horizontal(1430,metal,[(0,114,343,'rm'),(.91,208,210,'lm'),(3.435,427,372,'lm'),(5.21,445,240,'lm'),(23.71,1180,240,'rm'),(25.485,1190,372,'rm'),(28.01,1404,210,'rm'),(28.92,1496,340,'lm')],
        ['0','0.91   Stem','3.435   End face','5.21   Sidewall','23.71   End face','25.485   Stem','28.01   Feedthrough','28.92'],
        'Metal conductor   /   28.92 in','Start on the 600 kV feedthrough. Follow the metal under the sleeves, across the resistor and up to the top terminal.',gold)
    text(60,1904,'The metal and chamber paths share the exposed resistor surface. Their distance scales differ because they start at different locations.',20,gray)
    save('geometry_paths')
if __name__=='__main__':
    main()
    paths()

