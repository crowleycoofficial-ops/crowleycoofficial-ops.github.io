"""EPISTEME I: versioned, replayable educational claim ledger.
Logical review steps are not historical observation timestamps.
No free-text inference or automatic admission of external evidence.
"""
import json,hashlib,sys
from pathlib import Path
from html import escape as h

STATES={
 "unknown":("Inconnu","Unknown"),
 "hypothesis":("Hypothèse","Hypothesis"),
 "supported":("Étayé dans le périmètre","Supported within scope"),
 "refuted":("Réfuté dans le périmètre","Refuted within scope"),
 "underdetermined":("Sous-déterminé","Underdetermined"),
 "uncertain":("Incertain","Uncertain"),
 "superseded":("Remplacé","Superseded")
}
TRANSITIONS={
 None:{"unknown","hypothesis"},
 "unknown":{"hypothesis","supported","refuted","uncertain","underdetermined"},
 "hypothesis":{"supported","refuted","uncertain","underdetermined","superseded"},
 "supported":{"uncertain","refuted","superseded"},
 "refuted":{"uncertain","supported","superseded"},
 "uncertain":{"supported","refuted","underdetermined","superseded"},
 "underdetermined":{"supported","refuted","uncertain","superseded"},
 "superseded":set()
}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def bi(fr,en):return {"fr":fr,"en":en}
def canonical(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def load(directory,file):
    raw=(directory/file).read_bytes();m=json.loads((directory/"manifest.json").read_text())
    require(sha(raw)==m["sha256"] and len(raw)==m["bytes"],"integrity")
    return json.loads(raw),m
def event_hash(event):return sha(canonical({k:v for k,v in event.items() if k!="event_sha256"}))
def append(events,claim,state,reason,evidence,case):
    prev=next((e for e in reversed(events) if e["claim"]==claim),None)
    e={"seq":len(events)+1,"claim":claim,"revision":1 if prev is None else prev["revision"]+1,
       "previous_state":None if prev is None else prev["state"],"state":state,
       "reason":reason,"evidence":evidence,"case":case,
       "previous_event_sha256":events[-1]["event_sha256"] if events else None,
       "time_basis":"logical-review-step"}
    e["event_sha256"]=event_hash(e);events.append(e)
    return e
def replay(claims,events,cases,until=None):
    """Validate the entire journal before returning an as-of logical state."""
    known={c["id"]:c for c in claims}
    require(len(known)==len(claims),"duplicate claim")
    require(until is None or type(until) is int and 0<=until<=len(events),"review step")
    current={};history={};last=None
    for i,e in enumerate(events,1):
        require(e["seq"]==i and e["previous_event_sha256"]==last and e["event_sha256"]==event_hash(e),"chain")
        cid=e["claim"];require(cid in known,"unknown claim")
        c=known[cid];prev=history.get(cid)
        old=prev["state"] if prev else None
        require(e["previous_state"]==old and e["revision"]==(prev["revision"]+1 if prev else 1),"revision")
        require(e["state"] in TRANSITIONS[old],"invalid transition")
        require(e["case"]==c["case"] and e["case"] in cases,"case identity")
        require(e["time_basis"]=="logical-review-step","time basis")
        require(all(isinstance(e["reason"].get(l),str) and e["reason"][l].strip() for l in ("fr","en")),"reason")
        require(isinstance(e["evidence"],list) and len(set(e["evidence"]))==len(e["evidence"]),"evidence list")
        require(set(e["evidence"])<=set(cases[e["case"]]["evidence"]),"evidence reference")
        if e["state"] in {"supported","refuted","uncertain","underdetermined","superseded"}:
            require(bool(e["evidence"]),"review without evidence")
        if e["state"]=="superseded":
            require(c.get("replacement") in known and c["replacement"]!=cid,"missing replacement")
        history[cid]=e;last=e["event_sha256"]
        if until is None or i<=until:current[cid]=e
    return current
def make_ledger(cases):
    expected={"D01":"compatible-different-metrics","D02":"a-compatible","D03":"a-lower-in-sample-error","D04":"discriminating-observation-missing"}
    require({k:v["outcome"] for k,v in cases.items()}==expected,"unexpected dialectica outcomes")
    require(cases["D01"]["comparison_observation"]==[9,0],"D01")
    require(cases["D02"]["comparison_observation"]=="2" and [h["prediction"] for h in cases["D02"]["hypotheses"]]==["2","3/2"],"D02")
    require(cases["D03"]["comparison_observation"]==["1/3","1"],"D03")
    require(cases["D04"]["comparison_observation"] is None and [h["prediction"] for h in cases["D04"]["hypotheses"]]==["17","18"],"D04")
    specs=[
      ("E01","D01",bi("La moyenne et la médiane peuvent évoluer différemment sur les séries données.","Mean and median can change differently on the given series."),"unknown","supported",bi("Le calcul donne des variations respectives de 9 et 0.","The calculation gives changes of 9 and 0.")),
      ("E02","D02",bi("Remplacer null par zéro conserve la moyenne des valeurs observées de cette série.","Replacing null with zero preserves the observed-value mean of this series."),"hypothesis","refuted",bi("Les deux calculs donnent 2 et 3/2. Les quantités ne coïncident pas.","The two calculations give 2 and 3/2. The quantities differ.")),
      ("E03","D03",bi("Le modèle A généralise mieux que B hors échantillon.","Model A generalizes better than B out of sample."),"hypothesis","uncertain",bi("Seule l'erreur sur le jeu fourni est mesurée ; aucun jeu indépendant.","Only error on the supplied data is measured; no independent dataset.")),
      ("E04","D04",bi("Les cinq points déterminent une unique extension fonctionnelle.","The five points determine a unique functional extension."),"hypothesis","refuted",bi("Deux fonctions coïncident sur ces points et divergent à x=5.","Two functions agree on these points and diverge at x=5.")),
      ("E05","D04",bi("Le résultat d'une nouvelle observation à x=5 est déterminé par les données disponibles.","The result of a new observation at x=5 is determined by the available data."),"unknown","underdetermined",bi("Les prédictions 17 et 18 sont distinctes ; aucune observation discriminante.","Predictions 17 and 18 differ; no discriminating observation."))]
    claims=[];events=[]
    for cid,k,statement,initial,final,reason in specs:
        claims.append({"id":cid,"case":k,"statement":statement,"scope":"synthetic-educational","limit":cases[k]["limit"]})
        append(events,cid,initial,bi("État initial de la démonstration ; pas une observation historique.","Initial demonstration state; not a historical observation."),[],k)
    for cid,k,statement,initial,final,reason in specs:
        append(events,cid,final,reason,list(cases[k]["evidence"]),k)
    return claims,events
def render(lang,report,cards):
    fr=lang=="fr";tr=lambda a,b:a if fr else b
    tx=lambda v:h(v[lang])
    sections=[]
    for c in report["claims"]:
        cid=c["id"];current=report["current"][cid]
        parts=[f'<article><h2>{cid} · {tx(c["statement"])}</h2><p><strong>{h(STATES[current["state"]][0 if fr else 1])}</strong></p><p>{tx(c["limit"])}</p>']
        for e in report["events"]:
            if e["claim"]!=cid:continue
            parts.append(f'<details><summary>{tr("Étape","Step")} {e["seq"]} · v{e["revision"]} · {h(STATES[e["state"]][0 if fr else 1])}</summary><p>{tx(e["reason"])}</p>')
            for id in e["evidence"]:
                card=cards[id];parts.append(f'<p><a href="../{lang}/{h(card["path"])}">{h(id)} · {tx(card["heading"])}</a></p>')
            parts.append('</details>')
        sections.append("".join(parts)+"</article>")
    other="en" if fr else "fr"
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>OCULUS XXIV / EPISTEME</title><link rel="stylesheet" href="../cognitio/style.css"></head><body><main><p class="kicker">LUX FEROX / OCULUS XXIV</p><h1>EPISTEME<span>.</span></h1><p>{tr("Registre pédagogique : 5 affirmations, 10 étapes logiques. Ce ne sont pas des dates historiques de mesure.","Educational ledger: 5 claims, 10 logical steps. These are not historical measurement dates.")}</p><p><a href="{other}.html">{other.upper()}</a> · <a href="../dialectica/{lang}.html">DIALECTICA</a> · <a href="ledger.json">JSON</a></p>{"".join(sections)}</main></body></html>'
def build(memory,dialectica,out):
    mem,mm=load(memory,"cards.json");d,dm=load(dialectica,"report.json")
    require(mem["schema"]=="oculus.memoria.v2" and d["schema"]=="oculus.dialectica.v1" and d["inputs"]["memory_sha256"]==mm["sha256"],"version")
    cards={c["id"]:c for c in mem["cards"]};cases={c["id"]:c for c in d["cases"]}
    require(len(cases)==4 and all(c["scope"]=="synthetic-educational" for c in cases.values()),"case scope")
    require(all(i in cards for c in cases.values() for i in c["evidence"]),"missing card")
    claims,events=make_ledger(cases);current=replay(claims,events,cases)
    report={"schema":"oculus.episteme.v1","edition":"2026-12-05","time_basis":"logical-review-step",
      "scope":"Educational claims only; logical demonstration of review history, not recorded historical observations.",
      "inputs":{"memory_sha256":mm["sha256"],"dialectica_sha256":dm["sha256"]},
      "claims":claims,"events":events,"current":current,"head_sha256":events[-1]["event_sha256"],
      "promotion":"none"}
    out.mkdir(parents=True,exist_ok=True)
    raw=canonical(report);(out/"ledger.json").write_bytes(raw)
    (out/"manifest.json").write_bytes(canonical({"schema":"oculus.episteme.manifest.v1","bytes":len(raw),"sha256":sha(raw),"head_sha256":report["head_sha256"],"inputs":report["inputs"]}))
    for l in ("fr","en"):(out/(l+".html")).write_text(render(l,report,cards),encoding="utf-8")
    print("EPISTEME_PASS",json.dumps({"claims":len(claims),"events":len(events),"states":{k:v["state"] for k,v in current.items()}}))
    return report
if __name__=="__main__":build(*map(Path,sys.argv[1:]))
