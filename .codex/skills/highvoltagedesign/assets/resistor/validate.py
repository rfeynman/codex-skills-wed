"""Independent sanity checks on the delivered files."""
from section import *
from solve import measure
from pypdf import PdfReader
import math,re,zipfile,csv,shutil
from PIL import Image
from xml.etree import ElementTree as ET
def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def intersects(a,b,c,d):
    return cross(a,b,c)*cross(a,b,d)<-1e-16 and cross(c,d,a)*cross(c,d,b)<-1e-16
def verify():
    p=sections()
    for i,path in enumerate(p[1:],1):
        assert math.dist(path[0],path[-1])<1e-8
        for j,(a,b) in enumerate(zip(path,path[1:])):
            for c,e in zip(path[j+2:],path[j+3:]):assert not intersects(a,b,c,e)
            for other in p[i+1:]:
                for c,e in zip(other,other[1:]):assert not intersects(a,b,c,e)
    at=chosen.check()
    for j in (6,7):
        assert min(r for r,z in p[j])>=.510-1e-7
        assert min(r for r,z in p[j] if min(z,25-z)>4.4)>=2.-1e-7
        assert min(min(z,25-z) for r,z in p[j])>.725+.35
        assert abs(max(r for r,z in p[j])-chosen.R)<1.e-8
    assert abs(at['OD']-2*chosen.R)<1e-8
    assert not re.search('Warning [0-9]+',(d/'OUTAUT.TXT').read_text(encoding='latin1'))
    print('Closed contours, arc tangencies, mirror, intersection, solver and clearance checks passed.')
    print(measure(d,160))
    for name in ['gas.csv','gas_002.csv']:
        traces=list(csv.DictReader((d/name).open()))
        assert len(traces)==5440
        assert all(float(r['V_kV'])>575 and float(r['E_kVcm'])>0 for r in traces if r['trace'] in ('1','3'))
    from probe import maps
    for k,r,z,er,ez,e,v in maps(d):
        if k==0 and ((2.5<r<4.6 and 1<z<24) or (.25<r<.51 and .725<min(z,25-z)<3.25)):assert v>0
        if k in [2,6,10,14,18,20,22,24]:assert v>0
    ET.parse(base/'section.svg')
    for img in base.glob('*.png'):Image.open(img).verify()
    for pdf,num in [('tank_dimensions.pdf',3),('field_report.pdf',7)]:
        doc=PdfReader(base/pdf);assert len(doc.pages)==num
        for pg in doc.pages:assert len(pg.extract_text())>75
    map_page=doc.pages[1]
    assert '2D electric field map' in map_page.extract_text()
    for page in doc.pages:
        assert 'evaluation used highvoltagedesign skill, download from' in page.extract_text(), 'Missing skill footer'
        links = [annotation.get_object().get('/A', {}) for annotation in page.get('/Annots', [])]
        assert any(action.get('/URI') == 'https://github.com/rfeynman/codex-skills-wed/tree/main/.codex/skills/highvoltagedesign' for action in links), 'Missing skill link'
    assert any(im.image.size==(301,1251) for im in map_page.images), 'Missing SF7 map'
    assert (base/'source.txt').read_text().strip()
    assert len(list(csv.DictReader((base/'ranking.csv').open())))==4
    assert (d/'tank.am').read_text()==(base/'selected.am').read_text()
    with zipfile.ZipFile(base/'surface_profiles.zip') as z:assert not z.testzip()
    peaks=list(csv.DictReader((d/'field_peaks.csv').open()))
    assert len(peaks)==25 and len(list(csv.DictReader((base/'geometry_points.csv').open())))==21
    print('Case provenance, 25 SF7 grids, PDFs, surface archive and geometry labels verified.')
if __name__=='__main__':verify()
