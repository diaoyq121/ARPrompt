"""Verify the released text and retrieval tables with standard Python 3. Run without -O."""
import argparse, ast, csv, hashlib, json
from collections import defaultdict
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

def check_lungcolon(bank, ids):
    expected = {
        'colon adenocarcinoma': 50, 'colon benign tissue': 50,
        'lung adenocarcinoma': 44, 'lung benign tissue': 45,
        'lung squamous cell carcinoma': 50,
    }
    groups = bank['attributes_by_class']
    assert list(expected) == bank['classes']
    assert {c: len(values) for c, values in groups.items()} == expected
    assert len(bank['sorted_candidates']) == sum(expected.values()) == 239
    assert all('crypt' not in t.lower() for t in groups['lung benign tissue'])
    sequences = ids['attribute_ids_in_pool_order']
    assert len(set(map(tuple, sequences))) == 239
    assert all(0 < len(seq) <= ids['length'] for seq in sequences)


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
    classes = list(rows('classes'))
    labels = {(r['task'], int(r['class_id'])):r['class_name'] for r in classes}
    attr_lists, teachers = defaultdict(list), defaultdict(list)
    for group,table,pos,txt in [(attr_lists,'class_pool','source_position','attribute'),
                                (teachers,'teacher_prompts','template_position','teacher_prompt')]:
        for r in rows(table):
            assert labels[r['task'],int(r['class_id'])] == r['class_name']
            entry = group[r['task'],r['class_name']]
            assert int(r[pos]) == len(entry)+1
            entry.append(r[txt])
    for summary in rows('summary'):
        n=summary['task']
        bank=read('candidate_pools/'+n+'.json')
        banks[n]=bank
        teacher=read('teacher_prompts/'+n+'.json')
        ids=read('token_ids/'+n+'.json')
        assert bank['classes']==list(teacher)==[r['class_name'] for r in classes if r['task']==n]
        if n == 'lungcolon':
            check_lungcolon(bank, ids)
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
    candidate_ids = defaultdict(list)
    for table in ['attributes','class_pool']:
        for r in rows(table):
            task, index = r['task'], int(r['attribute_id'])
            assert index >= 0 and banks[task]['sorted_candidates'][index] == r['attribute']
            if table == 'attributes':
                candidate_ids[task].append(index)
    for task, bank in banks.items():
        assert sorted(candidate_ids[task]) == list(range(len(bank['sorted_candidates'])))
    for r in rows('model_prompts'):
        assert labels[r['task'],int(r['class_id'])] == r['class_name']
        assert r['tokenizer_input']==r['CTX_INIT']+' x '+r['class_name'].replace('_',' ')+'.'
        assert r['effective_position']=='middle'
    assert (len(banks),len(classes),sum(map(len,attr_lists.values())),sum(map(len,teachers.values())),
            sum(len(b['sorted_candidates']) for b in banks.values()))==(10,49,2350,2450,2347)
    # Retrieval statistics cover the nine datasets with matching run records.
    expected = {(task, shots, seed) for task in banks if task != 'lungcolon'
                for shots in (16, 64) for seed in (42, 1024, 3407)}
    runs = list(rows('runs'))
    assert len(runs) == len(expected) and {key(r) for r in runs} == expected
    for r in runs:
        assert r['pool_sha256'] == sha(root / 'candidate_pools' / (r['task'] + '.json'))
    checks = list(rows('verification'))
    assert len(checks) == 27 and {key(r) for r in checks} == {k for k in expected if k[1] == 16}
    counts = defaultdict(dict)
    for r in rows('retrieval_counts'):
        by_id = counts[key(r)]
        index = int(r['attribute_id'])
        assert index not in by_id
        by_id[index] = int(r['images_retrieving_id'])
    stats = list(rows('coverage'))
    assert len(stats) == len(expected) and {key(r) for r in stats} == set(counts) == expected
    for r in stats:
        n = len(banks[r['task']]['sorted_candidates'])
        frequencies = counts[key(r)]
        assert set(frequencies) == set(range(n)) and int(r['candidates']) == n
        assert int(r['top_k']) == 5 and sum(frequencies.values()) == 5 * int(r['images'])
        assert sum(v > 0 for v in frequencies.values()) == int(r['distinct_retrieved'])
    print('Verified 10 banks, 49 classes, 2,347 candidates and 2,450 teacher entries.')
    print('Verified 54 retrieval summaries and 27 checkpoint records for 9 datasets excluding LC25000.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--upstream',type=Path)
    main(p.parse_args().upstream)
