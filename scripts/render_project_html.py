#!/usr/bin/env python3
"""Render project canonical Markdown as an HTML reader, without promoting candidates."""
from __future__ import annotations
import argparse, base64, hashlib, html, json, re, subprocess, sys
from pathlib import Path
from output_state import canonical_markdown_path
from side_story_contract import validate_side_stories, load_side_stories, assert_rendered_side_stories
ROOT = Path(__file__).resolve().parents[1]
CSS = '''<style>body{max-width:760px;margin:auto;padding:clamp(20px,5vw,55px);font:19px/1.7 Georgia,serif;color:#27312d;background:#fffdf9}h1,h2,h3{font-family:system-ui;line-height:1.2;color:#234447}h2{margin-top:2.4em}img{max-width:100%;height:auto}a{color:#17665f;overflow-wrap:anywhere}@media print{body{font-size:12pt}h2{break-after:avoid}figure{break-inside:avoid}}</style>'''
def digest(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('project',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--include-candidates',action='store_true'); a=p.parse_args(); project=a.project.resolve()
 subprocess.run([sys.executable,str(ROOT/'scripts/qa_composition_pipeline.py'),str(project)],check=True)
 canonical=canonical_markdown_path(project); text=canonical.read_text(encoding='utf-8'); errors,warnings,count,coverage=validate_side_stories(project,check_render=True)
 if errors: raise SystemExit('; '.join(errors))
 assert_rendered_side_stories(project,text)
 stories=load_side_stories(project); candidate=[s for _,s in stories if s.get('status')=='candidate']
 # Markers are retained in canonical and removed from the reader only after retention validation.
 reader=re.sub(r'<!--\s*\[SIDE-STORY:[^\]]+\][^>]*-->', '', text)
 reader=re.sub(r'\[SIDE-STORY:[^\]]+\]', '', reader)
 if a.include_candidates and candidate:
  reader+='\n\n## Détours en cours d’enquête\n\nCes propositions sont candidates : leur présence ne constitue ni une validation humaine ni leur promotion.\n'
  for s in candidate:
   reader+='\n### '+str(s.get('title',''))+'\n\n'+str((s.get('content') or {}).get('body_markdown',''))+'\n\n*Piste '+str(s['id'])+' — candidate.*\n'
 result=subprocess.run(['pandoc','--standalone','-f','gfm','-t','html5','--metadata','title=Étude historique — édition candidate'],input=reader,text=True,capture_output=True,check=True)
 out=result.stdout.replace('</head>',CSS+'</head>')
 svg=project/'04_graph'/'graphe_candidat.svg'
 if svg.exists():
  fig='<figure><img alt="Graphe de recherche candidat" src="data:image/svg+xml;base64,'+base64.b64encode(svg.read_bytes()).decode()+'"><figcaption>Graphe candidat ; les liens ne prouvent pas à eux seuls une causalité.</figcaption></figure>'
  out=out.replace('</body>',fig+'</body>')
 a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(out,encoding='utf-8')
 manifest={'canonical':str(canonical.relative_to(project)),'canonical_sha256':digest(canonical.read_bytes()),'html_sha256':digest(a.output.read_bytes()),'candidate_annex_included':a.include_candidates,'stories':{s['id']:s['status'] for _,s in stories},'promoted_count':sum(s.get('status')=='promoted' for _,s in stories),'candidate_count':len(candidate),'graph_sha256':digest(svg.read_bytes()) if svg.exists() else None,'render':'pandoc gfm to standalone HTML','human_validation':False}
 a.output.with_suffix('.manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('HTML:',a.output,'canonical:',canonical,'candidates:',len(candidate),'promoted:',manifest['promoted_count'])
if __name__=='__main__': main()
