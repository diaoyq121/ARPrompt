"""Verify the released text and retrieval tables with standard Python 3. Run without -O."""
import argparse, ast, csv, hashlib, json
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent

def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def rows(table):
    with (root / (table+'.csv')).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)

def read(file):
    return json.loads((root / file).read_text(encoding="utf-8"))

def key(r):
    return (r['task'],int(r['shots']),int(r['seed']))

def main(upstream):
    if not __debug__:
        raise RuntimeError('Run Python without -O to enable the checks.')
    for line in (root/'SHA256SUMS').read_text().splitlines():
        signature, name = line.split('  ', 1)
        assert sha(root/name) == signature, name
    if upstream:
        assert sha(upstream)==read('versions.json')['class_descriptions']['sha256']
        tree = ast.parse(upstream.read_bytes())
        templates = ast.literal_eval([n.value for n in tree.body if isinstance(n,ast.Assign)
                                      and getattr(n.targets[0],'id','')=='BIOMEDCOOP_TEMPLATES'][-1])
    banks = {}
    attr_lists, teachers = defaultdict(list), defaultdict(list)
    for group,table,pos,txt in [(attr_lists,'class_pool','source_position','attribute'),
                                (teachers,'teacher_prompts','template_position','teacher_prompt')]:
        for r in rows(table):
            entry = group[r['task'],r['class_name']]
            assert int(r[pos]) == len(entry)+1
            entry.append(r[txt])
    classes = list(rows('classes'))
    for summary in rows('summary'):
        n=summary['task']
        bank=read('candidate_pools/'+n+'.json')
        banks[n]=bank
        teacher=read('teacher_prompts/'+n+'.json')
        ids=read('token_ids/'+n+'.json')
        assert bank['classes']==list(teacher)==[r['class_name'] for r in classes if r['task']==n]
        combined=[]
        for c in bank['classes']:
            assert attr_lists[n,c]==bank['attributes_by_class'][c]
            combined.extend(attr_lists[n,c])
            assert teacher[c]==teachers[n,c] and len(teacher[c])==len(ids['teacher_ids_by_class'][c])==50
            if upstream:
                assert templates[c][:50]==teacher[c]
        assert sorted(set(combined))==bank['sorted_candidates']
        assert len(combined)==int(summary['class_entries'])
        assert len(ids['attribute_ids_in_pool_order'])==len(set(combined))==int(summary['attributes'])
    for table in ['attributes','class_pool']:
        for r in rows(table):
            assert banks[r['task']]['sorted_candidates'][int(r['attribute_id'])]==r['attribute']
    for r in rows('model_prompts'):
        assert r['tokenizer_input']==r['CTX_INIT']+' x '+r['class_name'].replace('_',' ')+'.'
        assert r['effective_position']=='middle'
    assert (len(banks),len(classes),sum(map(len,attr_lists.values())),sum(map(len,teachers.values())),
            sum(len(b['sorted_candidates']) for b in banks.values()))==(10,49,2350,2450,2297)
    runs=set()
    for r in rows('runs'):
        runs.add(key(r))
        assert r['pool_sha256']==sha(root/'candidate_pools'/(r['task']+'.json'))
    counts=defaultdict(dict)
    for r in rows('retrieval_counts'):
        counts[key(r)][int(r['attribute_id'])]=int(r['images_retrieving_id'])
    stats={key(r):r for r in rows('coverage')}
    assert len(runs)==60 and runs==set(stats)==set(counts)
    for k,r in stats.items():
        n=len(banks[k[0]]['sorted_candidates'])
        assert set(counts[k])==set(range(n)) and int(r['candidates'])==n
        assert sum(counts[k].values())==5*int(r['images'])
        assert sum(v>0 for v in counts[k].values())==int(r['distinct_retrieved'])
    lc=banks['lungcolon']
    assert len(lc['sorted_candidates'])==189
    assert lc['attributes_by_class']['colon adenocarcinoma']==lc['attributes_by_class']['colon benign tissue']
    outside = {}
    for cap in [20,30]:
        prefix={t for lst in lc['attributes_by_class'].values() for t in lst[:cap]}
        outside[cap]={i for i,t in enumerate(lc['sorted_candidates']) if t not in prefix}
    checked=defaultdict(Counter)
    indexes=defaultdict(set)
    violations=Counter()
    for r in rows('lc25000_16shot_top5'):
        k=('lungcolon',16,int(r['seed']))
        top=[int(r['rank_'+str(i)]) for i in range(1,6)]
        assert len(set(top))==5 and min(top)>=0 and max(top)<189
        assert int(r['test_index']) not in indexes[k]
        indexes[k].add(int(r['test_index']))
        checked[k].update(top)
        for cap in outside:
            violations[k,cap]+=int(bool(set(top)&outside[cap]))
    assert len(checked)==3
    for k in sorted(checked):
        assert indexes[k]==set(range(7500))
        assert all(checked[k][i]==counts[k][i] for i in range(189))
        for cap in outside:
            assert violations[k,cap]==int(stats[k]['images_outside_first_'+str(cap)])
        print('LC25000, 16 shots, seed',k[-1],'- distinct IDs',len(checked[k]),'- outside first 20',violations[k,20])
    print('Verified 10 banks, 49 classes, 2,297 candidates, 2,450 teacher entries and 60 run summaries.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--upstream',type=Path)
    main(p.parse_args().upstream)
