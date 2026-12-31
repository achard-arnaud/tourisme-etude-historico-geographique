"""Contrôle du récit parallèle, des 4 versions et de leurs pièces. Python standard."""
from pathlib import Path
import hashlib
import json
import re
from collections import defaultdict

P = Path(__file__).resolve().parents[1]
OUT = P / '09_output/porto_chronologique'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


def check():
    prev = []
    for n in (21, 22, 23):
        corpus = read(P / f'05_sources/evidence_r{n}.json')
        assert corpus['fragments'][:len(prev)] == prev
        prev = corpus['fragments']
    fs = {f['id']: f for f in prev}
    assert len(fs) == len(prev) == 216
    claims = {r['id']: r for p in P.glob('01_arcs/*/claims/*.json') for r in [read(p)]}
    sources = {r['id']: r for p in P.glob('05_sources/source_register*.json') for r in read(p)}
    for f in prev:
        assert sha(f['excerpt']) == f['sha256']
        assert f['source_id'] in claims[f['claim_id']]['source_ids']
        assert f['claim_id'] in sources[f['source_id']]['claims_supported']
    ix = read(OUT / 'index_fragments.json')
    assert sorted(f['id'] for rows in ix.values() for f in rows) == sorted(fs)
    for arc, rows in ix.items():
        for row in rows:
            assert all(fs[row['id']][key] == value for key, value in row.items())
            assert claims[row['claim_id']]['arc'] == arc
    audit = {d['id']: d for d in read(OUT / 'placements.json')}
    assert audit.keys() == fs.keys()
    for v, revision in enumerate(read(OUT / 'revisions.json')):
        registry = read(OUT / f'paragraphes_v{v}.json')
        raw = (OUT / registry['file']).read_text(encoding='utf-8')
        assert sha(raw) == registry['sha256']
        plain = raw.replace('\n>\n> ', '\n\n')
        used, stories = defaultdict(list), defaultdict(list)
        cursor = 0
        for row in registry['paragraphs']:
            t = row['text']
            cursor = plain.index(t, cursor) + len(t)
            assert sha(t) == row['sha256']
            selected = [fs[k] for k in row['fragment_ids']]
            assert selected
            for key in ('claim_id', 'source_id'):
                assert sorted({f[key] for f in selected}) == row[key + 's']
            n = row['section'].split('.')[0]
            for f in selected:
                used[f['id']].append([int(n) if n.isdigit() else 0, row['id'], row['side_story']])
            if row['side_story']:
                stories[row['side_story']].append(row)
        assert len(used) == revision['fragments']
        assert len(stories) == revision['stories']
        assert all(used.get(k, []) == a['positions'][f'v{v}'] for k, a in audit.items())
        if v == 3:
            assert set(fs) - set(used) == {'PT-F014', 'PT-F059'}
            notes = (OUT / 'notes.md').read_text(encoding='utf-8')
            assert set(re.findall(r'PT-F[0-9]+', notes)) == set(used)
            for sid, rows in stories.items():
                side = read(OUT.parent / 'side_stories' / (sid + '.json'))
                body = '\n\n'.join(r['text'] for r in rows)
                assert plain.count(side['render']['marker']) == 1
                assert side['content']['body_markdown'] == body
                assert side['placement']['return_to'][7:] in plain.split(body)[1]
                for key in ('claim_ids', 'source_ids'):
                    assert sorted({i for r in rows for i in r[key]}) == side['lineage'][key]
        print('V', v, len(registry['paragraphs']), 'paragraphes,', len(used), 'fragments,', len(stories), 'détours')
    for r in (22, 23):
        result = read(P / f'04_graph/result_r{r}.json')
        assert result['status'] == 'candidate_evidence'
        assert not any(result['structural'].values())
        assert not result['automatic_promotion']


if __name__ == '__main__':
    check()
