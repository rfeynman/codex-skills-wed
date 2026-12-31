"""Seven-sheet field report linked to the archived raw sweep and plots."""
import os
fonts=os.path.join(os.environ.get("WINDIR",r"C:\Windows"),"Fonts")+os.sep
from section import chosen as s,base,d
import csv,math,shutil,zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as metrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
for k,font in [('a','arial'),('b','arialbd')]:
    metrics.registerFont(TTFont(k,fonts+font+'.ttf'))
def data(path):return list(csv.DictReader((base/path).open()))
for img in (base/'surfaces').glob('*.png'):shutil.copyfile(img,base/img.name)
with zipfile.ZipFile(base/'surface_profiles.zip','w',zipfile.ZIP_DEFLATED) as z:
    for path in (base/'surfaces').rglob('*'):
        if path.is_file():z.write(path,path.relative_to(base))
    for n in ['gas.csv','gas_002.csv','field_peaks.csv']:z.write(d/n,'recommended/'+n)
    for n in ['geometry_points.csv','geometry_points.png','geometry_paths.png']:z.write(base/n,n)
rows=data('scan.csv')
def row(name):return next(x for x in rows if x['case']==name)
def grid(folder):
    points=data(folder+'/field_peaks.csv')
    return [max(float(points[j]['peak_kVcm']) for j in [i,i+8]) for i in range(8)]
def gas(folder):
    return max(float(x['E_kVcm']) for x in data(folder+'/gas.csv') if x['trace'] in ['1','3'])
a=next(x for x in rows if x['mesh']=='180' and x['z']==str(s.z) and float(x['roll'])==s.roll)
tag=a['case'][0]
b=row(tag+'160')
g=grid('recommended')
p=canvas.Canvas(str(base/'field_report.pdf'),pagesize=(792,1008))
p.setTitle('Resistor tank | 03 | Spherical shell design study')
ink='#132c40';blue='#075b89';teal='#006c68';grey='#486477';orange='#9b411a'

SKILL_FOOTER_PREFIX = 'evaluation used highvoltagedesign skill, download from '
SKILL_URL = 'https://github.com/rfeynman/codex-skills-wed/tree/main/.codex/skills/highvoltagedesign'

def text(x,y,t,n=11,c=ink,bold=False):
    p.setFont('b' if bold else 'a',n);p.setFillColor(HexColor(c));p.drawString(x,1008-y,t)
def box(x,y,w,h,c):
    p.setFillColor(HexColor(c));p.rect(x,1008-y-h,w,h,stroke=0,fill=1)
def para(y,t,n=12):
    for l in simpleSplit(t,'a',n,706):
        text(43,y,l,n);y+=n*1.38
    return y
def page(i,title,subtitle):
    text(42,36,'RESISTOR NETWORK     /     ELECTROSTATICS     /     REVISION 03',10,blue,True)
    text(637,36,'+600 kV DC',10,teal,True)
    text(41,74,title,23,ink,True);text(43,99,subtitle,11,grey)
    box(42,112,708,1,blue);box(42,957,708,1,blue)
    text(43,978,'Superfish   /   25 in tank   /   Coordinates in inches   /   Comparative model only',10,grey)
    text(703,978,f'{i}  /  7',10,blue,True)

    p.saveState()
    right = 750
    baseline = 17
    size = 8
    url_width = metrics.stringWidth(SKILL_URL, 'a', size)
    p.setFont('a', size)
    p.setFillColor(HexColor(grey))
    p.drawRightString(right - url_width, baseline, SKILL_FOOTER_PREFIX)
    p.setFillColor(HexColor(blue))
    p.drawRightString(right, baseline, SKILL_URL)
    p.linkURL(SKILL_URL, (right - url_width, baseline - 2, right, baseline + size))
    p.restoreState()
def table(y,widths,records,x0=42):
    for i,values in enumerate(records):
        x=x0;box(x0,y,sum(widths),27,ink if not i else '#eaf2f6' if i%2 else '#f6f9fb')
        for label,w in zip(values,widths):
            assert metrics.stringWidth(label,'b',10)<w-9,(label,w)
            text(x+6,y+18,label,10,'#ffffff' if not i else ink,not i or x==x0);x+=w
        y+=27
    return y
page(1,'Spherical shields for the 25-inch tank','Results for the two-ended axisymmetric model, with uniform potential on the resistor and both shells.')
for k,(head,val) in enumerate([('SPHERE OD',f'{2*s.R:.3f} in'),('WALL', '0.125 in'),('CHAMBER SFO   /   160',f"{float(b['peak']):.2f} kV/cm")]):
    x=42+240*k;box(x,132,228,75,'#eaf2f6')
    text(x+13,154,head,10,blue,True);text(x+13,187,val,20,ink,True)
text(42,241,'Selected geometry',15,blue,True)
para(266,f'Both main arcs have X0 = 0. The outer radius is {s.R:.3f} in and the inner radius is {s.R-.125:.3f} in. Centers lie at z = {s.z:.4f} and {25-s.z:.4f}. The shell remains spherical between its tangent blends. The local rolls allow the coated stem and the resistor to pass through.')
para(334,f'The plate gap is {s.check()["plate_gap"]:.4f} in. The opening provides 0.260 in radial clearance to the sleeve, including 0.010 in above the requested minimum. The resistor has 0.100 in clearance to the return. See drawing RN-03-02 for arc centers and angles.')
text(42,402,'Matched boundary comparison',15,blue,True)
records=[['Model','Mesh per in','Chamber','Opening','Sleeve','Backside','Junction*']]
old=row('offset180')
baseline=dict(peak=202.76,rim=196.06,sleeve=187.35,backside=208.84,joint=.00073586,mesh=160)
if (base/'baseline').exists():
    from solve import measure
    baseline.update(measure(base/'baseline',160))
for label,record in [('02 offset',baseline),('03 spherical',b),('02 offset',old),('03 spherical',a)]:
    records.append([label,str(record['mesh'])]+[f'{float(record[k]):.2f}' for k in ['peak','rim','sleeve','backside']]+[f"{1000*float(record['joint']):.3f}"])
table(418,[153,96,92,91,84,93,99],records)
text(42,574,'SFO maxima in kV/cm, except *shielded junction in V/cm. Mesh is the nominal end resolution.',10,grey)
text(42,588,(base/'source.txt').read_text().strip(),10,teal)
text(42,612,'Where the field moved',15,blue,True)
para(634,f"At 180 intervals/in the chamber boundary peak changed by {100*(float(a['peak'])/float(old['peak'])-1):.1f}%. On the selected SFO trace the shell peak is at the opening. On the 160 mesh, SF7 reaches {g[7]:.2f} kV/cm at the return and {gas('recommended'):.2f} kV/cm at the sleeve gas offset of 0.001 in. Sleeve and backside peaks increased. Check the 0.015 in inner bend for manufacturability.")
para(710,f"On the 180 mesh the highest embedded SFO value is {float(a['global_peak']):.2f} kV/cm at the sharp feedthrough step. The model embeds the step in the end dielectric. The plots use the 160 mesh. The original 180 grid showed spurious zeros in open space. Only SFO results are used for that mesh.")
text(42,784,'Scope and remaining checks',15,blue,True)
para(810,'The confirmed comparison uses ideal conductors at ground and +600 kV, air with relative permittivity 1, generic sleeves at 4 and end dielectrics at 8.4. Both detached shells require a bias connection. The continuous sleeve bond shields the chamber-side junction. A void could expose a new junction.')
para(881,'No pass/fail limit was applied. Include the upper pancake connector, lower gun feedthrough, actual supports, bond details and service conditions before evaluating equipment performance.')
p.showPage()
def map_page():
    '''Render the same verified 160-mesh SF7 field and AM contours as section.svg.'''
    import io,base64
    from reportlab.lib.utils import ImageReader
    from section import raster,sections
    page(2,'2D electric field map','Field magnitude |E| in the r-z plane. Both views share one color scale and use the 160-interval end mesh.')
    image,colors=raster()
    src=ImageReader(io.BytesIO(base64.b64decode(image)))
    assert src.getSize()==(301,1251)
    profiles=sections()
    peaks=data('recommended/field_peaks.csv')
    assert peaks[0]['feature']=='full' and int(peaks[0]['points'])==301*1251
    def line(x,y,u,v,color=ink,lw=.7):
        p.setStrokeColor(HexColor(color));p.setLineWidth(lw)
        p.line(x,1008-y,u,1008-v)
    def center(x,y,label,n=10,c=grey,bold=False):
        text(x-metrics.stringWidth(label,'b' if bold else 'a',n)/2,y,label,n,c,bold)
    def view(x,y,scale,rmax,zmin,zstep):
        def xy(r,z):return x+scale*r,y+scale*(25-z)
        right,bottom=xy(rmax,zmin)
        p.saveState()
        frame=p.beginPath();frame.rect(x,1008-bottom,right-x,bottom-y)
        p.clipPath(frame,stroke=0,fill=0)
        # The returned grid spans r = 0.125..6. Pixel centers coincide with its nodes.
        dr=5.875/300
        p.drawImage(src,x+scale*(.125-dr/2),1008-y-scale*25.01,301*dr*scale,1251*.02*scale)
        for k in [1,2,3,4,5,6,7,8]:
            contour=p.beginPath()
            for j,(r,z) in enumerate(profiles[k]):
                u,v=xy(r,z)
                (contour.lineTo if j else contour.moveTo)(u,1008-v)
            contour.close()
            if k>=5:p.setFillColor(HexColor('#abbeca' if k==8 else '#edf2f6'))
            p.setLineWidth(.55 if scale<30 else .85)
            p.setStrokeColor(HexColor(ink if k>=5 else '#ffffff'))
            p.drawPath(contour,stroke=1,fill=int(k>=5))
        p.restoreState()
        p.setStrokeColor(HexColor(grey));p.setLineWidth(.6)
        p.rect(x,1008-bottom,right-x,bottom-y,stroke=1,fill=0)
        for z in range(25,math.ceil(zmin)-1,-zstep):
            v=xy(0,z)[1]
            line(x-4,v,x,v);text(x-21,v+3,str(z),10,grey)
        for r in range(0,int(rmax)+1,2 if scale<30 else 1):
            u=xy(r,zmin)[0]
            line(u,bottom,u,bottom+4);center(u,bottom+16,str(r))
        center((right+x)/2,bottom+32,'r (in)',11,ink,True)
        return xy
    text(43,145,'Full tank',14,blue,True)
    text(320,145,'Upper feedthrough and spherical shell',14,blue,True)
    text(48,166,'z (in)',10,ink,True);text(321,166,'z (in)',10,ink,True)
    full=view(68,179,26,6,0,5)
    zoom=view(342,179,85,4.8,19.6,1)
    p.saveState();p.setDash(4,2);p.setLineWidth(1.0)
    p.setStrokeColor(HexColor('#ffffff'))
    p.rect(69,1008-179-5.4*26,4.8*26-1,5.4*26-1,stroke=1,fill=0)
    p.restoreState()
    text(246,298,'|E|',11,ink,True);text(246,315,'kV/cm',10,ink,True)
    p.saveState()
    rect=p.beginPath();rect.rect(247,1008-682,15,350)
    p.clipPath(rect,stroke=0,fill=0)
    p.linearGradient(247,1008-682,247,1008-332,[HexColor('#'+c) for c in colors])
    p.restoreState()
    for j in range(8):
        v=682-50*j
        line(262,v,266,v)
        text(270,v+3,str(30*j)+('+' if j==7 else ''),10,ink)
    def marker(key,pt,u,v):
        x,y=zoom(float(pt['r_in']),float(pt['z_in']))
        for color,width in [('#ffffff',2.6),(ink,1.15)]:line(x,y,u,v,color,width)
        p.setStrokeColor(HexColor('#ffffff'));p.setFillColor(HexColor(ink));p.setLineWidth(1.1)
        p.circle(x,1008-y,2.8,stroke=1,fill=1);p.circle(u,1008-v,10,stroke=1,fill=1)
        center(u,v+3.5,key,10,'#ffffff',True)
    entries=[('A','Resistor-side return',8,16,587,602),('B','Opening roll',2,10,470,254),
             ('C','Gas beside sleeve',19,21,395,211),('E','Outer spherical wall',4,12,610,415)]
    for k,_,lo,hi,u,v in entries:marker(k,peaks[hi-1],u,v)
    text(320,709,'Local SF7 peaks  /  kV/cm',14,blue,True)
    rows=[['ID','Location','Bottom','Top']]
    for k,name,lo,hi,u,v in entries:
        rows.append([k,name]+[f"{float(peaks[j-1]['peak_kVcm']):.2f}" for j in [lo,hi]])
    table(723,[37,196,97,100],rows,x0=320)
    box(44,896,15,10,'#edf2f6');text(66,905,'+600 kV conductors',10,ink)
    box(44,918,15,10,'#abbeca');text(66,927,'Grounded tank',10,ink)
    text(320,882,'The scale saturates at 210 kV/cm. Finer grids resolve small',10.5,grey)
    text(320,897,'features beyond the full map resolution. C lies 0.001 in into the gas.',10.5,grey)
    text(320,921,'The dashed box marks the enlarged area. White lines indicate',10.5,grey)
    text(320,936,'dielectric boundaries. The SF7 grid begins at r = 0.125 in.',10.5,grey)
    p.showPage()

map_page()

for i,name,title,sub in [(3,'geometry_points','Field locations and measured boundaries','The enlarged section shows the bottom end. The table compares corresponding sites at both ends.'),(4,'geometry_paths','How to read each surface trace','The origin and direction of surface distance change with the path. The horizontal diagrams run bottom to top.')]:
    page(i,title,sub)
    p.drawImage(str(base/(name+'.png')),44,57,704,830,preserveAspectRatio=True,anchor='c')
    p.showPage()
for i,u,v,title,sub in [(5,'balls','chamber','Shell and chamber surfaces','The ball trace closes at its bore. The chamber trace begins on the grounded retaining lip.'),(6,'metal','sleeves','Conductors and sleeve exteriors','The metal trace follows the +600 kV conductor under each dielectric sleeve. The sleeve exterior has its own potential.'),(7,'gas_side','position','Gas samples and position sensitivity','The top graph uses the selected geometry. The 0.160 in roll sweep below uses the comparison data identified on page 1.')]:
    page(i,title,sub)
    for file,y in [(u,486),(v,65)]:
        p.drawImage(str(base/(file+'.png')),66,y,660,412,preserveAspectRatio=True,anchor='c')
    p.showPage()
p.save()
