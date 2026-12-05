"""EPISTEMOLOGIA: reproducible scoped knowledge journal from fixed scientific benchmarks.
No external inference, individual profiling, automatic approval or publication.
"""
import argparse,json,re,sys
from pathlib import Path
from observatorium_falsificatio import evaluate as falsificatio
from observatorium_empirica import evaluate as empirica
from observatorium_incertitudo import evaluate as incertitudo
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.epistemologia.v1"
GENESIS="0"*64
STATES={"refuted_in_scope","not_refuted_in_scope","underdetermined","insufficient_information","observed_in_scope"}
MAX_EVENTS=1000
DEFINITIONS={
 "causal-zero":{"statement":"The causal effect of X on Y equals zero.","scope":"Two fixed binary SCM candidates; evidence may be restricted to observational or stipulated interventional distributions.","origin":"synthetic"},
 "observational-equality":{"statement":"The unadjusted observational contrast equals the intervention contrast.","scope":"Fixed confounded binary SCM of CAUSALITAS.","origin":"synthetic"},
 "adjusted-equality":{"statement":"Adjustment on U recovers the intervention contrast.","scope":"Fixed confounded binary SCM, specified graph and positive support.","origin":"synthetic"},
 "rare-rate":{"statement":"The Bernoulli event probability is below 0.05.","scope":"Hypothetical independent constant-rate trials, one-sided exact test at alpha 0.05.","origin":"synthetic"},
 "pontius-prediction":{"statement":"Quadratic holdout RMSE is lower than linear holdout RMSE.","scope":"NIST Pontius 40 observed rows; first 20 fit, last 20 test at repeated input levels.","origin":"observed_benchmark"},
 "pontius-interval":{"statement":"A finite nominal 95 percent grouped interval is available.","scope":"INCERTITUDO retrospective Pontius blocked protocol, OLS, eight calibration groups per fold.","origin":"observed_benchmark"}
}
def resolve(obj,path):
    require(isinstance(path,list) and 1<=len(path)<=12,"evidence locator")
    for p in path:
        if isinstance(obj,dict):
            require(isinstance(p,str) and p in obj,"unknown evidence field")
        elif isinstance(obj,list):
            require(type(p) is int and 0<=p<len(obj),"unknown evidence index")
        else:raise ValueError("invalid evidence path")
        obj=obj[p]
    return obj
def reports_for(p,n):
    reports={"falsificatio":falsificatio(),"empirica":empirica(p),"incertitudo":incertitudo(p,n)}
    require(reports["falsificatio"]["status"]=="pass" and reports["empirica"]["status"]=="pass" and reports["incertitudo"]["interval_fit_failures"]==0,"upstream benchmark failure")
    return reports
def verify_reports(reports):
    require(set(reports)=={"falsificatio","empirica","incertitudo"},"report set")
    for k,r in reports.items():
        require(isinstance(r,dict) and r.get("schema")=="observatorium."+k+".v1","report schema")
        h=r.get("report_sha256")
        require(isinstance(h,str) and re.fullmatch(r"[a-f0-9]{64}",h) and h==digest({a:b for a,b in r.items() if a!="report_sha256"}),"report digest")
        require(r.get("publication_state")=="not_reviewed","report state")
def reference(reports,key,path):
    r=reports[key];value=resolve(r,path)
    return {"report":key,"report_sha256":r["report_sha256"],"locator":path,"value_sha256":digest(value)}
def specs(reports):
    f=reports["falsificatio"];e=reports["empirica"];i=reports["incertitudo"]
    def causal(index,identifier,reason,limit):
        h=f["hypotheses"][index]
        return (identifier,h["state"],[reference(reports,"falsificatio",["hypotheses",index])],reason,limit)
    out=[
      causal(3,"causal-zero","The same observed joint distribution allows zero and nonzero effects.","Only two specified candidate models; no causal identification from the marginal distribution."),
      causal(0,"observational-equality","Exact counterexample: observed contrast 3/4 versus intervention 1/2.","Fixed synthetic model; not a claim about all populations."),
      causal(1,"adjusted-equality","Exact adjustment recovers 1/2 in the specified graph.","Graph and support assumptions are stipulated, not empirically established."),
      ("rare-rate","insufficient_information",[reference(reports,"falsificatio",["zero_event_tests",0])],"Zero events in 10 hypothetical trials do not reject the bound.","No actual trials; non-rejection is not proof of absence.")
    ]
    require(f["zero_event_tests"][0]["decision"]=="inconclusive" and f["zero_event_tests"][3]["decision"]=="evidence_below_bound","unexpected rare-event fixture")
    require(e["holdout"]["quadratic_relative_rmse_reduction"]>0,"unexpected holdout result")
    out.append(("pontius-prediction","observed_in_scope",[reference(reports,"empirica",["holdout"])],"Computed holdout comparison favors quadratic on this fixed benchmark.","Same instrument and input levels; no external transfer claim."))
    s=i["datasets"][0]["summary"][2]
    require(s["method"]=="ols" and s["nominal_percent"]==95 and s["finite_points"]["n"]==0 and s["unbounded_points"]==40,"unexpected interval fixture")
    out.append(("pontius-interval","refuted_in_scope",[reference(reports,"incertitudo",["datasets",0,"summary",2])],"No finite interval at nominal 95 percent under the stated calibration rule.","Exchangeability not established; no general coverage guarantee."))
    out.extend([
      causal(4,"causal-zero","Additional stipulated intervention eliminates the zero-effect candidate.","Hypothetical interventional evidence in a fixed model, not an actual experiment."),
      ("rare-rate","not_refuted_in_scope",[reference(reports,"falsificatio",["zero_event_tests",3])],"Zero events in 100 hypothetical trials reject the 0.05 lower bound at alpha 0.05.","Separate hypothetical scenario, not longitudinal observations; cannot establish p=0.")
    ])
    return out
def construct(reports):
    verify_reports(reports)
    events=[];latest={};tip=GENESIS
    for identifier,state,refs,reason,limit in specs(reports):
        prev=latest.get(identifier)
        payload={"sequence":len(events)+1,"previous_sha256":tip,"claim_id":identifier,
                 "revision":1 if prev is None else prev["revision"]+1,
                 "supersedes":None if prev is None else prev["event_sha256"],
                 "definition_sha256":digest(DEFINITIONS[identifier]),"state":state,
                 "evidence":refs,"reason":reason,"limitations":limit,"review_state":"requires_review"}
        event={**payload,"event_sha256":digest(payload)}
        events.append(event);latest[identifier]=event;tip=event["event_sha256"]
    return {"schema":SCHEMA,"definitions":DEFINITIONS,"events":events,"tip_sha256":tip,"publication_state":"not_reviewed"}
def replay(journal,reports):
    verify_reports(reports)
    require(set(journal)=={"schema","definitions","events","tip_sha256","publication_state"} and journal["schema"]==SCHEMA and journal["publication_state"]=="not_reviewed","journal contract")
    require(journal["definitions"]==DEFINITIONS,"definition change requires a new protocol")
    require(isinstance(journal["events"],list) and 1<=len(journal["events"])<=MAX_EVENTS,"event count")
    latest={};tip=GENESIS
    for seq,event in enumerate(journal["events"],1):
        require(set(event)=={"sequence","previous_sha256","claim_id","revision","supersedes","definition_sha256","state","evidence","reason","limitations","review_state","event_sha256"},"event fields")
        identifier=event["claim_id"];require(identifier in DEFINITIONS,"unknown proposition")
        prev=latest.get(identifier)
        require(type(event["sequence"]) is int and event["sequence"]==seq and event["previous_sha256"]==tip,"chain order")
        require(type(event["revision"]) is int and event["revision"]==(prev["revision"]+1 if prev else 1) and event["supersedes"]==(prev["event_sha256"] if prev else None),"revision linkage")
        require(event["definition_sha256"]==digest(DEFINITIONS[identifier]) and event["state"] in STATES and event["review_state"]=="requires_review","event status")
        require(all(isinstance(event[k],str) and 0<len(event[k])<=1000 for k in ("reason","limitations")),"reason/limit")
        require(isinstance(event["evidence"],list) and 1<=len(event["evidence"])<=8,"evidence count")
        for r in event["evidence"]:
            require(r==reference(reports,r["report"],r["locator"]),"evidence binding")
        require(event["event_sha256"]==digest({k:v for k,v in event.items() if k!="event_sha256"}),"event digest")
        tip=event["event_sha256"];latest[identifier]=event
    require(journal["tip_sha256"]==tip,"chain tip")
    # This first release accepts only the deterministic reviewed protocol, not arbitrary assertions.
    require(journal==construct(reports),"journal differs from fixed replay protocol")
    payload={"schema":SCHEMA,"tip_sha256":tip,"event_count":len(journal["events"]),
             "proposition_count":len(latest),"revision_count":len(journal["events"])-len(latest),
             "states":[{"claim_id":k,**DEFINITIONS[k],"latest":v} for k,v in sorted(latest.items())],
             "publication_state":"not_reviewed","truth_score":None}
    return {**payload,"index_sha256":digest(payload)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("pontius","norris","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    try:
        require(all(p.stat().st_size<=100000 for p in (a.pontius,a.norris)),"input limit")
        reports=reports_for(json.loads(a.pontius.read_text()),json.loads(a.norris.read_text()))
        journal=construct(reports);index=replay(journal,reports)
        files={"journal.json":json_bytes(journal),"index.json":json_bytes(index)}
        for k,r in reports.items():files["evidence/"+k+".json"]=json_bytes(r)
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in sorted(files.items())},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({k:v for k,v in index.items() if k!="states"}))
        print(json.dumps({"states":[{"id":s["claim_id"],"revision":s["latest"]["revision"],"state":s["latest"]["state"],"origin":s["origin"]} for s in index["states"]]}))
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError) as e:
        print("EPISTEMOLOGIA: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
