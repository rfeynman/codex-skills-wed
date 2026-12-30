"""Engineering reference sheets for the recommended 25 in axisymmetric tank."""
import os
fonts=os.path.join(os.environ.get("WINDIR",r"C:\Windows"),"Fonts")+os.sep
from pathlib import Path
import math,re,sys
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as col
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
from section import sections,chosen as s
from geometry import polar,sind,cosd
R=s.R; ZC=s.z; B=s.lip; W0=s.roll
rc,zc,al,rr,zr,ar,rt,zt=s.layout()
dims=s.check()
assert s.bore==.51 and s.throat==2 and s.end==90
base=Path(__file__).resolve().parent
pdf=base/'tank_dimensions.pdf'
P=sections()
for n,file in [('a','arial'),('b','arialbd')]:
    pdfmetrics.registerFont(TTFont(n,fonts+file+'.ttf'))
W,H=1224,792
c=canvas.Canvas(str(pdf),pagesize=(W,H),pageCompression=1)
c.setTitle('25 inch resistor tank | Dimensioned sections | Iteration 03')
c.setAuthor('Resistor network study')
ink='#132c40'; dim='#075b89'; gray='#445f71'; pale='#deeaf1'; light='#f0f5f8'; thin='#98afba'; accent='#a0411d'; wh='#ffffff'
styles=[None,('#e3ebee','#9fb0bc',-1,6),('#e3ebee','#9fb0bc',-1,6),('#f8e8c3','#c78e44',1,4),('#f8e8c3','#c78e44',1,4),('#d9e6f0','#98b7cc',1,7),('#b5dcde','#57969d',-1,4),('#b5dcde','#57969d',-1,4),('#c6cfd8','#82929e',1,5)]
def rect(x,y,w,h,fill=None,edge=None,lw=.6):
    c.setLineWidth(lw)
    if edge:c.setStrokeColor(col(edge))
    if fill:c.setFillColor(col(fill))
    c.rect(x,H-y-h,w,h,stroke=int(bool(edge)),fill=int(bool(fill)))
def ln(x,y,u,v,color=ink,w=.6,dash=None):
    c.setLineWidth(w);c.setStrokeColor(col(color));c.setDash(dash or [])
    c.line(x,H-y,u,H-v)
def txt(x,y,t,size=10,font='a',color=ink,align='l',angle=0,mask=False):
    c.saveState();c.translate(x,H-y);c.rotate(angle)
    width=pdfmetrics.stringWidth(t,font,size)
    X={'l':0,'c':-width/2,'r':-width}[align]
    if mask:
        c.setFillColor(col(wh));c.rect(X-2,-size*.54,width+4,size*1.1,stroke=0,fill=1)
    c.setFillColor(col(color));c.setFont(font,size);c.drawString(X,-size*.34,t);c.restoreState()
def path(pts):
    p=c.beginPath()
    for i,(x,y) in enumerate(pts):(p.lineTo if i else p.moveTo)(x,H-y)
    p.close();return p
def poly(pts,fill,edge=None,w=.85):
    c.setDash([]);c.setLineWidth(w);c.setFillColor(col(fill))
    if edge:c.setStrokeColor(col(edge))
    c.drawPath(path(pts),fill=1,stroke=int(bool(edge)))
def section(f,ids,clip,mirror=False):
    x,y,u,v=clip
    c.saveState()
    c.clipPath(path([(x,y),(u,y),(u,v),(x,v)]),stroke=0)
    for i in ids:
        fill,hatch,sl,step=styles[i]
        for sign in ([1,-1] if mirror else [1]):
            ps=[f(z,r*sign) for r,z in P[i]]
            x1=max(x,min(p[0] for p in ps));x2=min(u,max(p[0] for p in ps))
            y1=max(y,min(p[1] for p in ps));y2=min(v,max(p[1] for p in ps))
            if x2<x1 or y2<y1:continue
            poly(ps,fill)
            c.saveState();c.clipPath(path(ps),stroke=0)
            for k in range(int(x1-y2+y1)-5,int(x2+y2-y1)+6,step):
                ln(k,y1,k+sl*(y2-y1),y2,hatch,.34)
            c.restoreState()
            c.setLineWidth(.98);c.setDash([]);c.setStrokeColor(col(ink));c.drawPath(path(ps),stroke=1,fill=0)
    c.restoreState()
def view(x,y,scale,z0=0,r0=0):
    return lambda z,r:(x+scale*72*(z-z0),y-scale*72*(r-r0))
def head(x,y,dx,dy,color=dim,l=6):
    a=math.atan2(dy,dx)
    poly([(x,y)]+[(x+l*math.cos(a+t),y+l*math.sin(a+t)) for t in [.22,-.22]],color)
def ext(x,y,u,v):
    d=math.hypot(u-x,v-y)
    if d>0:ln(x+2*(u-x)/d,y+2*(v-y)/d,u+3*(u-x)/d,v+3*(v-y)/d,dim,.43)
def hd(x1,x2,y,y1,y2,s,at=None,color=dim):
    if x1>x2:x1,x2,y1,y2=x2,x1,y2,y1
    if y1!=None:ext(x1,y1,x1,y)
    if y2!=None:ext(x2,y2,x2,y)
    middle=(x1+x2)/2
    if at is None:at=middle
    outside=at<x1 or at>x2
    length=pdfmetrics.stringWidth(s,'b',10)/2
    a=min(x1-10,at-length-5) if outside else x1
    b=max(x2+10,at+length+5) if outside else x2
    ln(a,y,b,y,color,.62)
    head(x1,y,-1 if outside else 1,0,color);head(x2,y,1 if outside else -1,0,color)
    txt(at,y,s,10,'b',color,'c',mask=True)
def vd(x,y1,y2,x1,x2,s,at=None,color=dim):
    if y1>y2:y1,y2,x1,x2=y2,y1,x2,x1
    if x1!=None:ext(x1,y1,x,y1)
    if x2!=None:ext(x2,y2,x,y2)
    if at is None:at=(y1+y2)/2
    outside=at<y1 or at>y2
    length=pdfmetrics.stringWidth(s,'b',10)/2
    a=min(y1-10,at-length-5) if outside else y1
    b=max(y2+10,at+length+5) if outside else y2
    ln(x,a,x,b,color,.62)
    head(x,y1,0,-1 if outside else 1,color);head(x,y2,0,1 if outside else -1,color)
    txt(x,at,s,10,'b',color,'c',90,True)
def lead(p,bend,end,s,sub='',color=dim):
    x,y=p;u,v=bend
    ln(x,y,u,v,color,.63);ln(u,v,end,v,color,.63)
    head(x,y,u-x,v-y,color)
    dr=1 if end>u else -1;align='l' if dr==1 else 'r'
    txt(end+dr*4,v,s,10.4,'b',color,align,mask=True)
    if sub:txt(end+dr*4,v+13,sub,9.5,'a',gray,align,mask=True)
def center(x,y,sz=7):
    ln(x-sz,y,x+sz,y,gray,.55);ln(x,y-sz,x,y+sz,gray,.55)
def axis(x,y,u,v):
    ln(x,y,u,v,gray,.6,[15,3,3,3])
def panel(x,y,t,scale):
    txt(x,y,t,12,'b')
    txt(x+pdfmetrics.stringWidth(t,'b',12)+11,y,scale,10,'b',dim)
def page(n,name,scale):
    c.setLineJoin(1)
    rect(18,18,1188,756,None,ink,1.1)
    txt(36,41,'RESISTOR NETWORK     /     600 kV     /     ITERATION 03',10,'b',dim)
    txt(35,66,name,21,'b')
    txt(1187,41,'ENGINEERING REVIEW     •     NOMINAL GEOMETRY',10,'b',accent,'r')
    txt(1187,65,'Dimensions in inches     /     Z along the tank axis     /     R from centerline',10,'a',gray,'r')
    ln(18,84,1206,84,ink,.9)
    ln(18,706,1206,706,ink,.9)
    for x in [555,820,988,1110]:ln(x,706,x,774,ink,.75)
    txt(35,722,'MODEL BASIS',8.5,'b',gray)
    txt(35,739,'25 in tank  /  Superfish section  /  recommended/tank.am',11,'b')
    txt(35,758,'Nominal dimensions only. Tolerances, hardware and material grades remain unspecified.',9.8,'a',gray)
    txt(570,722,'DRAWING',8.5,'b',gray);txt(570,745,f'RN-03-{n:02d}',16,'b')
    txt(805,745,'REVIEW COPY',10,'b',accent,'r')
    txt(835,722,'SCALE AT 100% PRINT',8.5,'b',gray);txt(835,745,scale,13,'b')
    txt(1001,722,'PAPER',8.5,'b',gray);txt(1001,745,'17 × 11 in',12,'b')
    txt(1124,722,'SHEET',8.5,'b',gray);txt(1124,745,f'{n} / 3',14,'b')
def table(x,y,widths,headers,rows,dy=19,size=10):
    for i,row in enumerate([headers]+rows):
        yy=y+dy*i
        rect(x,yy,sum(widths),dy,ink if not i else (light if i%2 else wh))
        k=x
        for j,(t,w) in enumerate(zip(row,widths)):
            assert pdfmetrics.stringWidth(t,'b' if not i or j==0 else 'a',size)<w-8,(t,w)
            txt(k+6,yy+dy/2,t,size,'b' if not i or j==0 else 'a',wh if not i else ink)
            k+=w
    ln(x,y+dy*(1+len(rows)),x+sum(widths),y+dy*(1+len(rows)),thin)
def assembly():
    page(1,'General arrangement  /  longitudinal section','1 : 2')
    f=view(162,390,.5)
    section(f,[1,2,3,4,5,6,7,8],(130,178,1080,606),True)
    axis(128,390,1095,390);axis(612,175,612,603)
    txt(119,390,'CL',10,'b',gray,'r')
    txt(621,211,'Z = 12.500',9,'b',gray,mask=True)
    # Axial station, tube and end interface dimensions.
    hd(162,1062,109,192,192,'25.000  OVERALL')
    hd(188.1,1035.9,135,227,227,'23.550  BETWEEN INSULATOR FACES')
    hd(279,945,161,321.6,321.6,'18.500  RESISTOR')
    hd(162,279,161,193,321.6,'3.250')
    hd(945,1062,161,321.6,193,'3.250')
    vd(58,192.468,587.532,162,162,'Ø10.974  END FLANGE')
    vd(100,215.4,564.6,165.6,165.6,'Ø9.700  INSULATOR')
    vd(1116,224.4,555.6,1026.9,1026.9,'Ø9.200  TANK ID')
    vd(1165,219.9,560.1,1013.76,1013.76,'Ø9.450  TANK OD')
    vd(516,321.6,458.4,None,None,'Ø3.800')
    L=f(ZC,0)[0];U=f(25-ZC,0)[0];y=f(0,R)[1];bot=f(0,-R)[1]
    vd(397,y,bot,L,L,f'Ø{2*R:.3f}  SHELL')
    for x in [L,U]:
        axis(x,282,x,502);center(x,390,5)
    hd(L,U,615,bot,bot,f'{25-2*ZC:.3f}  SHELL CENTER SPACING')
    hd(162,L,615,587.53,bot,f'{ZC:.4f}')
    hd(U,1062,615,bot,587.53,f'{ZC:.4f}')
    lead(f(ZC-1.11,math.sqrt(R**2-1.11**2)),(292,255),319,'2X   SPHERICAL SHELL','Profile and returns on sheet 2')
    lead(f(.725,2.8),(216,244),222,'PLATE')
    lead(f(9.6,4.6),(556,264),568,'GROUND TUBE','0.125 wall')
    lead(f(25-ZC+1.11,math.sqrt(R**2-1.11**2)),(930,272),898,'SHELL WALL   0.125')
    lead(f(24.275,3.3),(1012,240),937,'END INSULATOR','Thickness 0.625')
    lead(f(23.57,-.25),(968,441),923,'COATED STEM','Both ends on sheet 3')
    lead(f(1.45,-.125),(230,429),240,'STEM')
    lead(f(6,-1.9),(431,515),471,'CENTERED RESISTOR','Both end faces flat in model')
    vd(740,224.4,y,None,U,f'{4.60-R:.3f} GAP',color=accent)
    vd(770,458.4,555.6,None,None,'2.700  RADIAL',color=accent)
    txt(162,639,'Z = 0    BOTTOM',10,'b',gray)
    txt(1062,639,'TOP    Z = 25.000',10,'b',gray,'r')
    txt(612,639,'Mirror plane at Z = 12.500',10,'b',gray,'c')
    ln(35,653,1187,653,thin)
    for x,i,t in [(38,5,'Resistor, feedthroughs and stems'),(309,6,'Two shells'),(464,4,'Bonded sleeves'),(635,1,'End insulators'),(810,8,'Grounded tank')]:
        rect(x,672,20,10,styles[i][0],ink);txt(x+28,677,t,10,'a')
    txt(1184,677,'Ø = diameter    /    R = radius',10,'b',gray,'r')
    c.showPage()


def shell():
    page(2,'Spherical shell  /  center on axis and rolled edges','As shown')
    ln(674,84,674,706,thin);ln(674,390,1206,390,thin)
    panel(36,107,'A    Lower shell in place','2 : 1')
    f=view(61,530,2,.725)
    section(f,[1,3,5,6],(35,148,647,531))
    axis(36,530,644,530)
    txt(643,542,'CL',9,'b',gray,'r')
    zmin=dims['z_min'];zmax=dims['z_max']
    x0=f(zmin,0)[0];x1=f(zmax,0)[0];xc=f(ZC,0)[0];yt=f(0,R)[1]
    hd(x0,x1,130,f(zmin,rc)[1],f(zmax,rr)[1],f'{zmax-zmin:.4f}   AXIAL ENVELOPE')
    hd(61,x0,253,268,f(zmin,rc)[1],f'{zmin-.725:.4f}',color=accent)
    txt((61+x0)/2,238,'GAP',9,'b',accent,'c')
    hd(61,xc,151,530,yt,f'{ZC-.725:.4f}  TO SPHERE CENTER')
    center(*f(ZC,0));axis(xc,165,xc,539)
    txt(xc+9,510,'C1',10,'b',gray,mask=True)
    vd(660,yt,530,xc,None,f'{R:.3f}  MAX RADIUS')
    lead(f(ZC-1.25,math.sqrt(R**2-1.25**2)),(226,179),209,f'R{R:.3f}')
    lead(f(ZC-1.25,math.sqrt((R-.125)**2-1.25**2)),(312,297),326,f'R{R-.125:.3f}  INNER')
    lead(f(ZC-1.52,math.sqrt((R-.0625)**2-1.52**2)),(202,246),180,'0.125 WALL')
    lead(f(zc+.0625,.5725),(215,411),235,'B   OPENING ROLL')
    lead(f(zr+B*sind(48),rr+B*cosd(48)),(558,159),550,'C   RETURN')
    txt(285,338,'SPHERE CENTER ON AXIS',11,'b',gray,'c')
    txt(285,361,f'X0 = 0.000     /     Y0 = {ZC:.4f}',10,'b',dim,'c')
    txt(285,379,f'Outside diameter   2 × {R:.3f} = {2*R:.3f}',10,'a',gray,'c')
    txt(510,347,'RESISTOR',11,'b',gray,'c',mask=True)
    hd(61,424.6,549,530,512,'2.525   COATED STEM')
    txt(520,549,'+Z  →',10,'b',gray,'c')
    rows=[]
    for name,r,z,b in [('C1   Sphere',0,ZC,R),('C2   Opening roll',rc,zc,W0),('C3   Opening tip',.5725,zc,0),('C4   Resistor return',rr,zr,B),('C5   Return tip',rt,zt,0)]:
        rows.append([name,f'{r:.4f}',f'{z:.4f}',f'{25-z:.4f}',f'{b:.4f} outer  /  {b-.125:.4f} inner' if b else '0.0625 semicircle'])
    table(36,565,[146,70,84,96,192],['Arc center','R coord.','Lower Z','Upper Z','Profile radii'],rows,18,9.7)
    txt(36,689,'Both main arcs share center C1 on the axis. The opening roll and return are tangent blends.',10,'b',ink)
    panel(682,107,'B    Feedthrough opening','6 : 1')
    b=view(873,367,6,zc,.25)
    section(b,[3,5,6],(680,130,1187,377))
    center(*b(zc,rc));center(*b(zc,.5725))
    txt(905,b(zc,rc)[1]+1,'C2',9,'b',gray)
    txt(890,213,'C3',9,'b',gray,mask=True)
    lead(b(zmin,rc),(752,169),744,f'R{W0:.3f}')
    lead(b(zc-W0+.125,rc),(925,152),968,f'R{W0-.125:.3f}   INNER')
    lead(b(zc+.0625,.5725),(960,199),995,'R0.0625   TIP')
    lead(b(zc,.51),(817,289),782,'Ø1.020 BORE')
    vd(967,b(0,.51)[1],b(0,.25)[1],873,None,'0.260',color=accent)
    txt(1013,264,'Sleeve OD  0.500',11,'b',accent)
    txt(1013,284,'0.520 diametral clearance',10,'a',gray)
    txt(1013,312,f'Outer tangent   {al:.4f}°',10,'b',ink)
    txt(1013,330,f'R {R*cosd(al):.5f}   /   Z {ZC+R*sind(al):.5f}',10,'a',gray)
    panel(682,414,'C    Resistor-side return','8 : 1')
    k=view(959,637,8,zr,1.9)
    section(k,[5,6],(681,436,1188,653))
    center(*k(zr,rr),6);center(*k(zt,rt),6)
    txt(936,558,'C4',9,'b',gray)
    txt(1018,546,'C5',9,'b',gray,mask=True)
    lead(k(zmax,rr),(1101,478),1123,f'R{B:.3f}')
    lead(k(zr+(B-.125)*.70710678,rr+(B-.125)*.70710678),(901,561),874,f'R{B-.125:.3f}   INNER')
    lead(k(zt,2),(1055,610),1080,'R0.0625   TIP')
    vd(756,k(0,2)[1],k(0,1.90)[1],k(zt,2)[0],None,'0.100',color=accent)
    txt(765,646,'Ø3.800 RESISTOR',10,'b',gray,mask=True)
    txt(936,611,'Ø4.000 THROAT',10,'b',ink,'c',mask=True)
    txt(682,672,f'Outer tangent   +{ar:.4f}°    /    R {R*cosd(ar):.5f}    /    Z {ZC+R*sind(ar):.5f}    /    Return ends at +90°',10,'b')
    txt(682,689,'Angles follow the lower section from +R toward +Z. Tangent coordinates are in inches.',9.6,'a',gray)
    c.showPage()

def ends():
    page(3,'End interfaces  /  feedthrough, insulation and tank','As shown')
    panel(36,110,'D    Lower feedthrough and sleeve','6 : 1')
    panel(666,110,'E    Lower flange and tube transition','4 : 1')
    ln(644,84,644,706,thin)
    f=view(115,546,6)
    section(f,[1,3,5],(86,195,615,548))
    axis(70,546,620,546)
    txt(77,559,'CL',9,'b',gray)
    hd(115,428.2,141,412,195,'0.725   TO PLATE FACE')
    hd(115,331,168,412,464.8,'0.500  SHOULDER')
    hd(331,428.2,168,464.8,437,'0.225')
    hd(158.2,428.2,239,195,195,'0.625   INSULATOR')
    hd(115,158.2,300,412,195,'0.100',82)
    vd(77,412.08,546,115,None,'Ø0.620')
    lead(f(.36,.31),(224,343),210,'Ø0.620   BORE')
    lead(f(.608,.188),(360,426),348,'Ø0.376   NECK')
    lead(f(.9,.25),(537,346),563,'Ø0.500')
    lead(f(.925,.125),(538,515),550,'Ø0.250')
    vd(457,438,492,None,None,'0.125',color=accent)
    txt(266,277,'END INSULATOR',11,'b',gray,'c',mask=True)
    txt(231,503,'FEEDTHROUGH',11,'b',gray,'c',mask=True)
    txt(573,410,'SLEEVE',9,'b',gray,'c')
    txt(490,519,'STEM',9,'b',gray,'c',mask=True)
    txt(115,564,'Z = 0',9,'b',gray,'c')
    txt(428,564,'Z = 0.725',9,'b',gray,'c')
    txt(36,588,'Stem and coating at each end',12,'b')
    ln(36,601,623,601,thin)
    for j,s in enumerate(['2X   Ø0.250 metal stem, Ø0.500 coated diameter, 0.125 radial dielectric thickness.',
                            '2X   Length 2.525 from the insulator face to the resistor. The coating ends at the resistor face.',
                            'Lower stem   Z = 0.725 to 3.250.     Upper stem   Z = 21.750 to 24.275.',
                            'The sleeve bonds to the plate and covers the feedthrough shoulder. No intervening void is modeled.']):
        txt(36,621+j*21,s,10.3,'a')
    k=view(738,208,4,0,5.487)
    section(k,[1,8],(690,178,1190,535))
    hd(738,1123.92,139,208,208,'1.340  FLANGE LENGTH')
    hd(738,1018.8,166,208,463,'0.975')
    hd(766.8,946.8,246,391,391,'0.625   SEAT')
    hd(946.8,1018.8,508,485,485,'0.250',color=dim)
    vd(685,k(0,5.487)[1],k(0,4.531)[1],738,738,'0.956')
    vd(1163,208,k(0,4.725)[1],1123.92,1123.92,'0.762')
    vd(1090,k(0,4.725)[1],k(0,4.60)[1],None,None,'0.125',388,color=accent)
    lead(k(.26,4.85),(789,352),805,'Ø9.700   SEAT')
    lead(k(.768,4.525),(965,543),1034,'Ø9.050   LIP')
    lead(k(.05,4.531),(737,532),706,'Ø9.062')
    txt(992,304,'GROUNDED FLANGE',11,'b',ink,'c',mask=True)
    txt(839,470,'INSULATOR',10,'b',gray,'c',mask=True)
    txt(667,562,'Grounded housing dimensions',12,'b')
    table(667,579,[195,138,177],['Feature','Diameter','Axial location at lower end'],[
        ['Flange outside','Ø10.974','Z = 0 to 1.340'],
        ['Front opening','Ø9.062','Z = 0 to 0.100'],
        ['Insulator seat','Ø9.700','Z = 0.100 to 0.725'],
        ['Inner retaining lip','Ø9.050','Z = 0.725 to 0.975'],
        ['Tube ID / OD','Ø9.200 / Ø9.450','ID starts 0.975, OD 1.340']],18,9.7)
    txt(667,697,'Upper end positions follow Z upper = 25.000 − Z lower.',9.5,'b',gray)
    c.showPage()


def export_dxf():
    # True arcs in the longitudinal section, X = Z, Y = signed R, in inches.
    layers=['0','INSULATORS','INSULATORS','SLEEVES','SLEEVES','CONDUCTOR','SHELL_BOTTOM','SHELL_TOP','TANK']
    colors=dict(zip(dict.fromkeys(layers),[7,4,30,5,3,3,7]))
    records=[]
    def pairs(*args):
        assert len(args)%2==0
        records.extend((str(k),format(v,'.12f') if isinstance(v,float) else str(v)) for k,v in zip(args[::2],args[1::2]))
    pairs(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',9,'$INSUNITS',70,1,9,'$LUNITS',70,2,9,'$LUPREC',70,6,
          9,'$EXTMIN',10,0,20,-5.487,30,0,9,'$EXTMAX',10,25,20,5.487,30,0,0,'ENDSEC')
    pairs(0,'SECTION',2,'TABLES',0,'TABLE',2,'LTYPE',70,1,0,'LTYPE',2,'CONTINUOUS',70,0,3,'Solid line',72,65,73,0,40,0,0,'ENDTAB')
    pairs(0,'TABLE',2,'LAYER',70,len(colors))
    for name,color in colors.items():
        pairs(0,'LAYER',2,name,70,0,62,color,6,'CONTINUOUS')
    pairs(0,'ENDTAB',0,'ENDSEC',0,'SECTION',2,'BLOCKS',0,'ENDSEC',0,'SECTION',2,'ENTITIES')
    i=-1
    radii=[]
    for line in (base/'recommended'/'tank.am').read_text().upper().splitlines():
        if line.startswith('&REG'):
            i+=1
            prev=None
        if i<1 or not line.startswith('&PO '):continue
        v={k:float(n) for k,n in re.findall(r'(\w+)\s*=\s*([0-9.-]+)',line)}
        arc='THETA' in v
        if arc:
            x,y,r=v['Y0'],v['X0'],v['R']
            b=math.radians(v['THETA'])
            pt=(x+r*math.sin(b),y+r*math.cos(b))
            assert abs(math.dist(prev,(x,y))-r)<1e-8
            radii.append(r)
        else:
            pt=(v['Y'],v['X'])
        if prev is not None and not (prev[1]==pt[1]==0):
            for sign in (1,-1):
                if arc:
                    start,stop=[math.degrees(math.atan2(sign*(t-y),s-x))%360 for s,t in (prev,pt)]
                    if (stop-start)%360>180:start,stop=stop,start
                    assert 0<(stop-start)%360<90.000001
                    pairs(0,'ARC',8,layers[i],10,x,20,sign*y,30,0,40,r,50,start,51,stop)
                else:
                    pairs(0,'LINE',8,layers[i],10,prev[0],20,sign*prev[1],30,0,11,pt[0],21,sign*pt[1],31,0)
        prev=pt
    pairs(0,'ENDSEC',0,'EOF')
    assert i==8 and radii==[round(a[2],10) for a in s.arcs()]*2
    path=base/'tank_section.dxf'
    path.write_text(''.join(k+'\n'+v+'\n' for k,v in records),encoding='ascii')
    # Reconstruct endpoints from saved DXF and check each layer for open ends.
    import collections
    raw=path.read_text().splitlines()
    ents=[]
    for k,v in zip(raw[::2],raw[1::2]):
        if k=='0':
            ent={}
            if v in ('ARC','LINE'):ents.append(ent)
        else:ent[k]=v
    counts=collections.Counter()
    for e in ents:
        x,y=float(e['10']),float(e['20'])
        if '40' in e:
            r=float(e['40'])
            ends=[(x+r*math.cos(a),y+r*math.sin(a)) for a in (math.radians(float(e[k])) for k in ('50','51'))]
        else:ends=[(x,y),(float(e['11']),float(e['21']))]
        for x,y in ends:counts[e['8'],round(x,8),round(y,8)]+=1
    assert all(q==2 for q in counts.values())
    assert sum('40' in e for e in ents)==56
    print(len(ents),'DXF entities including 56 true arcs. All contours closed.')

def check_dimensions():
    for i,vertices in [(5,[(.31,0),(.31,.5),(.188,.5),(.188,.725),(.125,.725),(.125,3.25),(1.9,3.25)]),
                       (3,[(.125,.725),(.25,.725),(.25,3.25),(.125,3.25)]),
                       (1,[(.31,.1),(4.85,.1),(4.85,.725),(.188,.725),(.188,.5),(.31,.5)]),
                       (8,[(4.531,0),(4.531,.1),(4.85,.1),(4.85,.725),(4.525,.725),(4.525,.975),(4.6,.975),(4.725,1.34),(5.487,1.34),(5.487,0)])]:
        for r,z in vertices:
            assert (r,z) in P[i] and (r,25-z) in P[{1:2,3:4}.get(i,i)]
    assert abs(max(r for r,z in P[6])-R)<1e-8
    for r,z in [(R,ZC),polar(0,ZC,R,al),polar(0,ZC,R,ar)]:
        assert min(math.dist((r,z),p) for p in P[6])<.00001
    assert abs(.5725-.0625-.25-.260)<1e-9
    assert abs(2.0625-.0625-1.9-.10)<1e-9
    print('Nominal geometry checks passed.')
check_dimensions()
export_dxf()


assembly()
shell()
ends()
c.save()
doc=PdfReader(pdf)
assert len(doc.pages)==3
for page in doc.pages:
    assert float(page.mediabox.width)==1224 and float(page.mediabox.height)==792
    print(len(page.extract_text()),'chars')

