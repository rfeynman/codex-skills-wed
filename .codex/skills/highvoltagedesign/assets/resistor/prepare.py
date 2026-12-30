from finalists import *
tag='c'
src=base/'checks'/(tag+'160')
conf=next(p for p in csv.DictReader((base/'checks'/'extra.csv').open()) if p['name']==src.name)
s=Shape(**{k:float(conf[k]) for k in asdict(Shape())})
out=base/'recommended'
shutil.copytree(src,out)
assert (out/'tank.am').read_text()==make(s,160)
write_geometry(s,out)
(out/'shape.json').write_text(json.dumps(asdict(s),indent=2)+'\n')
shutil.copyfile(out/'field_peaks.csv',base/'field_peaks.csv')
(base/'surfaces').mkdir(exist_ok=True)
def data(f):
    with f.open() as stream:return list(csv.DictReader(stream))
def basic(d):
    peaks=data(d/'field_peaks.csv')
    def value(i):return max(float(peaks[j-1]['peak_kVcm']) for j in [i,i+8])
    gas=max(float(p['E_kVcm']) for p in data(d/'gas.csv') if p['trace'] in ['1','3'])
    return [value(2),value(8),gas,value(4),value(6)]
def comparison():
    with (base/'surfaces'/'position_summary.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('shift_in gap_in opening_SF7 return_SF7 gas_001_SF7 outer_SF7 sleeve_grid_SF7 SFO_chamber'.split())
        for name,dz in [('minus05',-.05),('minus02',-.02),('',0),('plus02',.02),('plus05',.05)]:
            d=base/'checks'/name if name else base/'matched'/'c000'
            w.writerow([dz,choices[0].check()['plate_gap']+dz,*basic(d),measure(d,160)['peak']])
comparison()
with (base/'scan.csv').open('w',newline='') as f:
    rows=[]
    for group in ['coarse','refine','fine','matched','checks','extra']:
        fl=base/('checks' if group=='extra' else group)/({'checks':'cases.csv','extra':'extra.csv'}.get(group,'scan.csv'))
        for r in data(fl):
            if 'name' in r:r['case']=r.pop('name');r['mesh']=r.pop('n')
            if 'r' in r:r['peak_r']=r.pop('r')
            rows.append(dict(stage=group,**r))
    w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
    w.writeheader();w.writerows(rows)
    print(len(rows),'trials',sum(bool(r.get('error')) for r in rows),'failed')
