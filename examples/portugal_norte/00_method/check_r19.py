"""Contrôle du récit et des fragments cumulés, depuis toute copie du projet."""
import hashlib,json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text())
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
fs=read('05_sources/evidence_r21.json')['fragments']
assert fs[:100]==read('05_sources/evidence_r18.json')['fragments']
assert len({f['id'] for f in fs})==len(fs)==132
for f in fs:assert sha(f['excerpt'])==f['sha256']
assert fs[:120]==read('05_sources/evidence_r19.json')['fragments']
for v in [1,2,3,4]:
 m=read('00_method/paragraphs_r21_v4.json' if v==4 else '00_method/paragraphs_r20_v3.json' if v==3 else f'00_method/paragraphs_r19_v{v}.json')
 name='mouture_r21.md' if v==4 else 'mouture_r20.md' if v==3 else 'mouture_r19.md' if v==2 else m['file']
 t=(root/'09_output'/name).read_text()
 assert sha(t)==m['sha256']
 t=t.replace('\n>\n> ', '\n\n')
 for p in m['paragraphs']:
  assert p['text'] in t and sha(p['text'])==p['sha256']
  selected=[f for f in fs if f['id'] in p['fragment_ids']]
  assert len(selected)==len(p['fragment_ids'])
  assert {f['claim_id'] for f in selected}==set(p['claim_ids'])
  assert {f['source_id'] for f in selected}==set(p['source_ids'])
  if p['side_story'] and v>=3:
   d=read('09_output/side_stories/'+p['side_story']+'.json')
   assert d['content']['body_markdown']==p['text']
   assert d['lineage']['claim_ids']==p['claim_ids']
   assert d['render']['marker'] in t
   assert d['placement']['return_to'][7:] in t.split(p['text'])[1]
 print(v,len(m['paragraphs']),'paragraphes contrôlés')

# La V4 a reçu ensuite des ajouts de terrain sans renumérotation des paragraphes.
live=read('00_method/edition_terrain_r21.json')
current=(root/'09_output'/live['file']).read_text()
assert sha(current)==live['sha256']
for row in m['paragraphs']:
    assert row['text'] in current.replace('\n>\n> ', '\n\n')
for link, checksum in live['detours'].items():
    assert '('+link+')' in current
    assert sha((root/'09_output'/link).read_text())==checksum
print('V4 enrichie et',len(live['detours']),'détours contrôlés')
