from probe import maps
from geometry import base,read_profiles,Shape
import json,zlib,struct,base64
d=base/'recommended'
chosen=Shape(**json.loads((d/'shape.json').read_text()))
def sections():
    p=read_profiles((d/'tank.am').read_text())
    assert p[6]==read_profiles(chosen.profile())[0] and p[7]==read_profiles(chosen.profile(True))[0]
    return p

def pack(n):return struct.pack('>I',n)
def chunk(k,data):return pack(len(data))+k+data+pack(zlib.crc32(k+data))
def raster():
    colors=['111e39','214971','237b93','37a795','abcf73','ffd059','f58443','c62940']
    ramp=[bytes.fromhex(x) for x in colors]
    def pix(e):
        w=min(e/30000,6.999999)
        i=int(w)
        return bytes(round(a+(b-a)*(w-i)) for a,b in zip(ramp[i],ramp[i+1]))
    rows=[]
    last=None
    for i,r,z,er,ez,e,v in maps(d):
        if i!=0:break
        if z!=last:
            rows.append(bytearray([0]))
            last=z
        rows[-1]+=pix(e)
    assert len(rows)==1251 and all(len(row)==904 for row in rows)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack(301)+pack(1251)+bytes([8,2,0,0,0]))+chunk(b'IDAT',zlib.compress(b''.join(reversed(rows))))+chunk(b'IEND',b'')
    return base64.b64encode(png).decode(),colors

def draw():
    image,colors=raster()
    p=sections()
    doc=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 950" width="1080" height="950" font-family="Segoe UI,Arial,sans-serif" fill="#15283d"><rect width="1080" height="950" fill="white"/>']
    put=doc.append
    def label(x,y,s,n=15,b=400,c='#15283d',align='start'):
        put(f'<text x="{x}" y="{y}" font-size="{n}" font-weight="{b}" fill="{c}" text-anchor="{align}">{s}</text>')
    def line(x,y,u,v,c='#56687b',w=1):
        put(f'<path d="M{x} {y}L{u} {v}" stroke="{c}" stroke-width="{w}"/>')
    def region(i,x0,y0,scale,color,stroke='none'):
        pts=' '.join(f'{x0+r*scale:.3f},{y0-z*scale:.3f}' for r,z in p[i])
        put(f'<polygon points="{pts}" fill="{color}" stroke="{stroke}" stroke-width="1.15"/>')
    label(46,46,'25 in resistor tank   /   +600 kV   /   spherical shells',29,600)
    label(46,76,'Axial section through the centerline     |     Dimensions in inches     |     POISSON and SF7',16)
    line(46,95,1020,95)
    label(64,130,'Electric field magnitude',18,600)
    x0=64
    # SF7 clips the radial grid at the smallest conductor radius.
    x1=x0+3.625
    width=29*5.875
    put(f'<image x="{x1-width/600}" y="149.71" width="{width*301/300}" height="725.58" preserveAspectRatio="none" href="data:image/png;base64,{image}"/>')
    for i in [5,6,7,8]:region(i,x0,875,29,'#bac8d3' if i==8 else '#edf1f6')
    for i in [1,2,3,4]:region(i,x0,875,29,'none','#d7eafa')
    for j in range(0,26,5):
        y=875-29*j
        label(50,y+5,str(j),13,align='end')
        line(56,y,64,y)
    for j in [0,2,4,6]:label(64+j*29,897,str(j),13,align='middle')
    label(142,920,'r (in)',15,align='middle')
    label(21,142,'z',15,600)
    put('<defs><linearGradient id="scale" x1="0%" y1="100%" x2="0%" y2="0%">')
    for i,col in enumerate(colors):put(f'<stop offset="{i/7}" stop-color="#{col}"/>')
    put('</linearGradient></defs><rect x="270" y="247" width="18" height="420" fill="url(#scale)"/>')
    label(270,226,'kV/cm',14,600)
    for i in range(8):label(296,672-60*i,str(30*i)+('+' if i==7 else ''),14)
    label(373,130,'Lower feedthrough and shield',18,600)
    put('<rect x="373" y="150" width="647" height="725" fill="#f1f6fa"/><clipPath id="zoom"><rect x="373" y="150" width="647" height="725"/></clipPath><g clip-path="url(#zoom)">')
    for i,col in [(1,'#ced9e4'),(3,'#e8b04d'),(5,'#46637c'),(6,'#78bad8')]:region(i,388,852,142,col,'#174562')
    put('</g>')
    label(525,254,'Resistor',18,600,'white','middle')
    label(525,283,'r = 1.900',15,400,'white','middle')
    label(525,308,'L = 18.500',15,400,'white','middle')
    label(807,204,'0.100 return gap',16,600)
    line(795,199,388+2*142,852-chosen.layout()[-1]*142)
    label(812,398,'0.125 shell wall',16,600)
    line(800,393,388+(chosen.R-.0625)*142,852-chosen.z*142)
    label(516,428,'Shielded junction',16,600)
    line(505,421,423.5,390.5)
    put('<circle cx="423.5" cy="390.5" r="5" fill="#d14424"/>')
    label(517,501,'Bonded sleeve',16,600)
    label(517,525,'0.125 thick',15)
    line(502,495,417,490)
    label(517,576,'0.125 stem radius',16,600)
    line(503,569,397,569)
    label(811,604,'Opening radius',16,600)
    label(811,627,f'{chosen.bore:.3f}',16)
    line(797,600,460.42,852-142*chosen.layout()[1])
    label(658,726,f'{chosen.bore-.25:.3f} radial clearance',16,600)
    line(646,720,442,852-142*chosen.layout()[1])
    label(810,804,'End insulator',16,600)
    label(373,912,'Both ends are mirrored about z = 12.500. The terminal step is unchanged.',15)
    put('</svg>')
    (base/'section.svg').write_text('\n'.join(doc),encoding='utf8')
if __name__=='__main__':draw()
