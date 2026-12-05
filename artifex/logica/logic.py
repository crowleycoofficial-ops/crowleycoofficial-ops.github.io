"""LOGICA I — finite propositional logic, explicit countermodels and Strong Kleene K3.
Educational formulas only; truth assignments are not real-world observations.
"""
import hashlib,itertools,json,re,sys
from pathlib import Path
from html import escape as h

OPS={"not":1,"and":2,"or":2,"implies":2,"iff":2}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def variables(formula,depth=0):
    need(depth<=12,"formula depth")
    if isinstance(formula,str):
        need(re.fullmatch(r"[A-Z][A-Z0-9_]{0,15}",formula),"variable")
        return {formula}
    need(isinstance(formula,list) and len(formula)>0 and isinstance(formula[0],str),"formula")
    op=formula[0];need(op in OPS and len(formula)==OPS[op]+1,"operator or arity")
    result=set()
    for arg in formula[1:]:result|=variables(arg,depth+1)
    return result
def evaluate(f,assignment):
    if isinstance(f,str):return assignment[f]
    op=f[0];a=evaluate(f[1],assignment)
    if op=="not":return 1-a if a!=.5 else .5
    b=evaluate(f[2],assignment)
    if op=="and":return min(a,b)
    if op=="or":return max(a,b)
    if op=="implies":return max(1-a,b)
    if op=="iff":return min(max(1-a,b),max(1-b,a))
    raise ValueError("operator")
def assignments(names,values):
    return (dict(zip(names,x)) for x in itertools.product(values,repeat=len(names)))
def check(premises,conclusion):
    need(isinstance(premises,list) and len(premises)<=8,"premises")
    names=variables(conclusion)
    for p in premises:names|=variables(p)
    need(len(names)<=8,"variable limit")
    names=sorted(names);rows=[];countermodels=[]
    for a in assignments(names,[0,1]):
        p=[evaluate(f,a) for f in premises];q=evaluate(conclusion,a)
        row={"assignment":a,"premises":p,"conclusion":q}
        rows.append(row)
        if all(v==1 for v in p) and q==0:countermodels.append(a)
    satisfiable=any(all(v==1 for v in r["premises"]) for r in rows)
    # Classical entailment from inconsistent premises is vacuous. Do not
    # present it as a usable proof: report the contradiction separately.
    return {"variables":names,"rows":rows,"premises_satisfiable":satisfiable,
      "classical_entailment":not countermodels,"usable_entailment":satisfiable and not countermodels,
      "status":"inconsistent-premises" if not satisfiable else "counterexample" if countermodels else "valid",
      "countermodels":countermodels}
def kleene(formula,assignment):
    names=variables(formula)
    need(len(names)<=8 and set(assignment)==names,"assignment")
    need(all(type(v) in (int,float) and v in (0,.5,1) for v in assignment.values()),"truth value")
    return evaluate(formula,assignment)

CASES=[
 ("L01","Modus ponens","Modus ponens",[["implies","P","Q"],"P"],"Q","valid"),
 ("L02","Affirmation du conséquent","Affirming the consequent",[["implies","P","Q"],"Q"],"P","counterexample"),
 ("L03","Modus tollens","Modus tollens",[["implies","P","Q"],["not","Q"]],["not","P"],"valid"),
 ("L04","Prémisses contradictoires","Inconsistent premises",["P",["not","P"]],"Q","inconsistent-premises"),
 ("L05","Chaîne d'implications","Implication chain",[["implies","P","Q"],["implies","Q","R"],"P"],"R","valid"),
 ("L06","Négation de l'antécédent","Denying the antecedent",[["implies","P","Q"],["not","P"]],["not","Q"],"counterexample"),
 ("L07","Loi de De Morgan","De Morgan's law",[],["iff",["not",["and","P","Q"]],["or",["not","P"],["not","Q"]]],"valid"),
 ("L08","Une disjonction ne fixe pas chaque terme","Disjunction does not fix either term",[["or","P","Q"]],"P","counterexample")
]
def canonical(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def render(lang,report):
    fr=lang=="fr";tr=lambda a,b:a if fr else b
    dump=lambda v:h(json.dumps(v,ensure_ascii=False))
    labels={"valid":tr("Valide","Valid"),"counterexample":tr("Contre-exemple","Counterexample"),"inconsistent-premises":tr("Prémisses incompatibles","Inconsistent premises")}
    sections=[]
    for c in report["cases"]:
        r=c["result"];sections.append(f'<article><h2>{c["id"]} · {h(c["title"][lang])}</h2><p><strong>{labels[r["status"]]}</strong></p><p>{tr("Prémisses","Premises")} : <code>{dump(c["premises"])}</code></p><p>{tr("Conclusion","Conclusion")} : <code>{dump(c["conclusion"])}</code></p><p>{tr("Contre-modèles","Countermodels")} : <code>{dump(r["countermodels"])}</code></p><details><summary>{tr("Table exhaustive","Exhaustive table")}</summary><pre>{dump(r["rows"])}</pre></details></article>')
    other="en" if fr else "fr"
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>OCULUS XXV / LOGICA</title><link rel="stylesheet" href="../cognitio/style.css"></head><body><main><p class="kicker">LUX FEROX / OCULUS XXV</p><h1>LOGICA<span>.</span></h1><p>{tr("Calcul propositionnel fini. Une implication logique ne démontre ni causalité ni vérité empirique des prémisses.","Finite propositional calculus. Logical implication establishes neither causation nor empirical truth of premises.")}</p><p><a href="{other}.html">{other.upper()}</a> · <a href="../episteme/{lang}.html">EPISTEME</a> · <a href="report.json">JSON</a></p>{"".join(sections)}<h2>K3</h2><p>{tr("0 = faux ; 0,5 = indéterminé ; 1 = vrai. Ce ne sont pas des probabilités.","0 = false; 0.5 = indeterminate; 1 = true. These are not probabilities.")}</p><pre>{dump(report["kleene"])}</pre></main></body></html>'
def build(episteme,out):
    raw=(episteme/"ledger.json").read_bytes();m=json.loads((episteme/"manifest.json").read_text())
    need(sha(raw)==m["sha256"] and len(raw)==m["bytes"],"episteme integrity")
    e=json.loads(raw);need(e["schema"]=="oculus.episteme.v1" and e["promotion"]=="none","episteme scope")
    cases=[]
    for id,fr,en,p,c,expected in CASES:
        r=check(p,c);need(r["status"]==expected,id)
        cases.append({"id":id,"title":{"fr":fr,"en":en},"premises":p,"conclusion":c,"result":r})
    table=[]
    for a in assignments(["P","Q"],[0,.5,1]):
        table.append({"assignment":a,"not_P":evaluate(["not","P"],a),"and":evaluate(["and","P","Q"],a),"or":evaluate(["or","P","Q"],a),"material_implication":evaluate(["implies","P","Q"],a)})
    report={"schema":"oculus.logica.v1","scope":"Fixed abstract educational formulas; no real-world claim classification.","episteme_sha256":m["sha256"],"cases":cases,"kleene":table,"promotion":"none"}
    out.mkdir(parents=True,exist_ok=True);data=canonical(report)
    (out/"report.json").write_bytes(data);(out/"manifest.json").write_bytes(canonical({"schema":"oculus.logica.manifest.v1","sha256":sha(data),"bytes":len(data),"episteme_sha256":m["sha256"]}))
    for l in ("fr","en"):(out/(l+".html")).write_text(render(l,report),encoding="utf-8")
    print("LOGICA_PASS",json.dumps({"cases":len(cases),"classical_rows":sum(len(c["result"]["rows"]) for c in cases),"kleene_rows":len(table),"status_counts":{s:sum(c["result"]["status"]==s for c in cases) for s in ["valid","counterexample","inconsistent-premises"]}}))
if __name__=="__main__":build(*map(Path,sys.argv[1:]))
