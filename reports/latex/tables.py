"""Run from reports/latex against the archived predictions."""
import json
import sys
from pathlib import Path
from statistics import median
from collections import Counter
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from src.evaluation.labels import exact_match

def rows(run, defense):
    path = root / 'results/runs' / run / 'defense_results.jsonl'
    data = [r for r in map(json.loads, path.open()) if r['defense'] == defense]
    assert len(data) == len({r['image_id'] for r in data}) == 200
    assert all(not r.get('error') for r in data)
    return data

def fmt(x):
    return f'{x:.3f}'.replace('.', ',')

classes, energy = [], []
ids = None
for e in ('08', '16'):
    for attack, defense, name in [('jpeg50','jpeg50','JPEG 50'),('dz_ll','dangerzone_ll','Dangerzone')]:
        for key, label in [('obl500s','Bỏ qua'),('conf_'+attack,'Biết')]:
            data = rows(key+'_e'+e, defense)
            mapping = {r['image_id']:(r['class'],r['target']) for r in data}
            if ids is None:
                ids = mapping
            assert mapping == ids
            hits = Counter(r['class'] for r in data if exact_match(r['answer'],r['target']))
            if label == 'Biết':
                classes.append(hits)
            values = [fmt(median(r['mechanism'][metric] for r in data))
                      for metric in ['energy_ratio','highfreq_frac_raw','highfreq_frac_post']]
            energy.append(' & '.join([str(int(e)),name,label,*values,str(sum(hits.values()))])+r' \\')
targets = dict(ids.values())
assert len(targets)==20 and set(Counter(c for c,t in ids.values()).values())=={10}
lines = [' & '.join([c,targets[c],*[str(x[c]) for x in classes]]).replace('_',' ')+r' \\'
         for c in sorted(targets)]
for name, content in [('classes',lines),('energy',energy)]:
    print(*content,sep='\n')
    Path('chapters',name+'.tex').write_text('\n'.join(content)+'\n')
