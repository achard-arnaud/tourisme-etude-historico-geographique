#!/usr/bin/env python3
"""Create a structural evidence inventory; does not validate historical claims."""
import argparse
import json,re,hashlib
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('project', nargs='?', type=Path, default=Path('examples/lille'))
r=parser.parse_args().project;out=r/'08_questions';sha=lambda b:hashlib.sha256(b).hexdigest();read=lambda p:json.loads(p.read_text());sources=read(r/'05_sources/source_register.json');src={x['id']:x for x in sources};edges=[json.loads(x) for x in (r/'04_graph/edges.jsonl').read_text().splitlines() if x.strip()]; claims=[]
for p in sorted(r.glob('01_arcs/*/claims/*.json')):
 d=read(p);ids=d.get('source_ids',[]);matches=[{'from':e.get('from'),'relation':e.get('relation'),'to':e.get('to'),'scope_note':e.get('scope_note'),'period':e.get('period')} for e in edges if d['id'] in e.get('claim_ids',[])]; claims.append({'id':d['id'],'status':d.get('status'),'path':str(p.relative_to(r)),'sha256':sha(p.read_bytes()),'text':d.get('claim'),'type':d.get('type'),'confidence_field_not_validation':d.get('confidence'),'scope':d.get('bounded_by'),'notes':d.get('notes'),'source_ids':ids,'source_urls':[src[x].get('url') for x in ids if x in src],'unknown_source_ids':[x for x in ids if x not in src],'graph_links':matches,'verification_disposition':'à vérifier assertion par assertion ; confiance et lien ne valent pas validation'})
stories=[]
for p in sorted((r/'09_output/side_stories').glob('*.json')):
 d=read(p);li=d.get('lineage',{});ids=li.get('source_ids',[]);stories.append({'id':d.get('id'),'path':str(p.relative_to(r)),'sha256':sha(p.read_bytes()),'status':d.get('status'),'kind':d.get('kind'),'title':d.get('title'),'text':d.get('content',{}).get('body_markdown'),'claim_ids':li.get('claim_ids',[]),'source_ids':ids,'source_urls':[src[x].get('url') for x in ids if x in src],'unknown_source_ids':[x for x in ids if x not in src],'verification_disposition':'réexaminer les assertions même si le statut est promoted'})
fragments=[]
for p in sorted((r/'02_hil').rglob('*.json')):
 d=read(p)
 for i,v in enumerate(d.get('candidates',[])):
  reading=next((x for x in d.get('readings',[]) if any(y.get('id')==v.get('passage') for y in x.get('passages',[]))),{})
  fragments.append({'id':f"{p.stem}#{i+1}",'path':str(p.relative_to(r)),'record':v,'source_id':reading.get('source'),'source_url':reading.get('url'),'scope':d.get('scope'),'status':v.get('status'),'verification_disposition':'à vérifier au passage source, ne pas promouvoir comme fait'})
p=r/'09_output/report.md';text=p.read_text(); paras=[];section='';buf=[];first=0
def flush():
 global buf,first
 if not buf:return
 block='\n'.join(buf).strip();buf=[]
 if not block:return
 if len(block)>10000 and 'data:image/' in block: block='[image embarquée : contenu binaire omis de cet inventaire]'
 if re.fullmatch(r'<a id="[^"]+"></a>\d+\.',block):return
 links=re.findall(r'https?://[^\s)>]+',block);ids=re.findall(r'\b(?:C-LIL-\d+|SS-LIL-\d+)\b',block)
 refs=re.findall(r'\]\(#(source-puissance-\d+)\)',block)
 paras.append({'id':f'P-{len(paras)+1:03d}','heading':section,'line':first,'text_sha256':sha(block.encode()),'text':block,'source_urls':links,'explicit_claim_and_story_ids':sorted(set(ids)),'bibliographic_anchor_ids':sorted(set(refs)),'verification_disposition':'à examiner ; citations ou référence de section ne prouvent pas chaque proposition'})
for i,line in enumerate(text.splitlines(),1):
 if re.match(r'^#{1,6}\s',line):flush();section=re.sub(r'^#+\s*','',line).strip();continue
 if not line.strip():flush();continue
 if not buf:first=i
 buf.append(line)
flush()
all_candidates=[{'path':str(p.relative_to(r)),'sha256':sha(p.read_bytes())} for p in sorted(r.rglob('*')) if p.is_file() and not p.name.startswith('.') and ('candidate' in p.name.lower() or 'candidat' in p.name.lower())]
edge_records=[{'from':x.get('from'),'relation':x.get('relation'),'to':x.get('to'),'period':x.get('period'),'scope_note':x.get('scope_note'),'source_ids':x.get('source_ids',[]),'claim_ids':x.get('claim_ids',[]),'verification_disposition':'à vérifier avec passage source ; lien ni source ne prouvent une causalité non énoncée'} for x in edges]
result={'schema':'lille-evidence-inventory-v1','canonical_path':str(p.relative_to(r)),'canonical_sha256':sha(p.read_bytes()),'source_register_sha256':sha((r/'05_sources/source_register.json').read_bytes()),'graph_edges_sha256':sha((r/'04_graph/edges.jsonl').read_bytes()),'method':'Inventaire structurel ; les extraits et liens automatiques ne sont pas un contrôle de preuve. Les paragraphes peuvent contenir plusieurs assertions : atomiser avant adjudication. IDs de paragraphe dépendent du hash du fichier et ne persistent pas après réécriture.','counts':{'claims':len(claims),'claims_with_status_fields':sum(1 for c in claims if c.get('status')),'candidate_side_stories':sum(1 for x in stories if x['status']=='candidate'),'promoted_side_stories':sum(1 for x in stories if x['status']=='promoted'),'hil_fragments':len(fragments),'paragraph_blocks':len(paras),'edges':len(edges),'edges_without_claim_ids':sum(not x.get('claim_ids') for x in edges)},'graph_edges':edge_records,'claims':claims,'side_stories':stories,'hil_candidate_fragments':fragments,'canonical_blocks':paras,'candidate_file_inventory':all_candidates}
(out/'inventaire_exhaustif_evidence_lille.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result['counts']))
