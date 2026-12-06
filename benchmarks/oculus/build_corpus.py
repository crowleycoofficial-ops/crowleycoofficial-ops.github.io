"""Rebuild only the public assistant corpus from committed inputs; no site deployment."""
import json, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root))
import assistant_pages, craft_pages, craft_profile, note_pages, research_pages
import substack_pages, substack_full, substack_index
out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'diagnostica-corpus')
out.mkdir(parents=True,exist_ok=True)
data=json.loads((root/'catalogue.json').read_text(encoding='utf-8'))
data['notes']=note_pages.load(root,data['books'])['notes']
profile=craft_profile.load(root,out)
craft=craft_pages.load(root)
history=craft_pages.load_history(root,craft)
research=research_pages.load(root)
data['substack']=substack_pages.load(root)
bodies=substack_full.load(root,data['substack'])
data['substack_rows']=substack_index.build(data['substack'],bodies,research,data['books'])
payload=assistant_pages.write_corpus(out,craft,history,research,data,profile)
# Reconstruct the prior input projection for a separate coverage A/B.
legacy=dict(payload,passages=[{k:v for k,v in p.items() if k not in ('document_id','language_scope','text_scope','evidence_key')} for p in payload['passages'] if p['kind']!='museum'])
(out/'legacy-corpus.json').write_text(json.dumps(legacy,ensure_ascii=False,indent=2),encoding='utf-8')
print(f"Built {len(payload['passages'])} passages; {len(bodies)} archived Substack bodies.")
