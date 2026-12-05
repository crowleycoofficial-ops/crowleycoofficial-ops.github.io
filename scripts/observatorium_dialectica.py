"""DIALECTICA: fixed scientific argument dependencies and grounded opposition.
Offline educational benchmark; no automated real-world argument extraction or adjudication.
"""
import argparse,json,sys
from pathlib import Path
from observatorium_epistemologia import reports_for,construct,replay,DEFINITIONS
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.dialectica.v1"
# Each premise is a stipulated scoped journal proposition. Rules are authored,
# not logical entailments discovered or proven by the engine.
RULES={
 "zero_candidate":{"premises":["causal-zero"],"requires":[],"conclusion":"Zero effect remains a supported candidate in the specified model space."},
 "raw_route":{"premises":["observational-equality"],"requires":[],"conclusion":"Use the raw contrast as the effect in the confounded fixture."},
 "adjusted_route":{"premises":["adjusted-equality"],"requires":[],"conclusion":"Use the adjusted contrast in the stipulated graph."},
 "contrast_route":{"premises":[],"requires":["raw_route","adjusted_route"],"conclusion":"Both specified contrast routes remain available."},
 "predictive_route":{"premises":["pontius-prediction"],"requires":[],"conclusion":"Quadratic model is favored on the fixed holdout benchmark."},
 "interval_route":{"premises":["pontius-interval"],"requires":[],"conclusion":"Finite nominal 95 percent interval is available in this protocol."},
 "joint_route":{"premises":[],"requires":["predictive_route","interval_route"],"conclusion":"Both prediction and finite 95 percent interval requirements are met."},
 "rare_route":{"premises":["rare-rate"],"requires":[],"conclusion":"Evidence below the stipulated rare-event bound is available."}
}
# Separate abstract Dung-style argument fixtures. Opposition is declared;
# do not interpret an attack as a logical contradiction between real propositions.
ATTACK_FIXTURES={
 "mutual_disagreement":{"nodes":["a","b"],"attacks":[["a","b"],["b","a"]]},
 "defense_chain":{"nodes":["a","b","c"],"attacks":[["a","b"],["b","c"]]},
 "self_attack":{"nodes":["a"],"attacks":[["a","a"]]}
}
SUPPORT_STATES={"not_refuted_in_scope","observed_in_scope"}
UNAVAILABLE_STATES={"underdetermined","insufficient_information","not_yet_recorded"}
def validate_rules(rules):
    require(isinstance(rules,dict) and 1<=len(rules)<=100,"rule count")
    for k,r in rules.items():
        require(isinstance(k,str) and set(r)=={"premises","requires","conclusion"},"rule fields")
        require(isinstance(r["premises"],list) and isinstance(r["requires"],list) and bool(r["premises"] or r["requires"]),"empty rule")
        require(len(set(r["premises"]))==len(r["premises"]) and set(r["premises"])<=set(DEFINITIONS),"premises")
        require(len(set(r["requires"]))==len(r["requires"]) and set(r["requires"])<=set(rules),"dependencies")
        require(isinstance(r["conclusion"],str) and 0<len(r["conclusion"])<=500,"conclusion")
    visiting=set();done=set();order=[]
    def visit(k):
        require(k not in visiting,"circular support dependency")
        if k in done:return
        visiting.add(k)
        for q in sorted(rules[k]["requires"]):visit(q)
        visiting.remove(k);done.add(k);order.append(k)
    for k in sorted(rules):visit(k)
    return order
def evaluate_support(rules,states):
    order=validate_rules(rules);results={}
    require(set(states)<=set(DEFINITIONS),"unknown proposition state")
    for k in order:
        r=rules[k];refuted=[];missing=[];blocked=[]
        for p in r["premises"]:
            state=states.get(p,"not_yet_recorded")
            require(state in SUPPORT_STATES|UNAVAILABLE_STATES|{"refuted_in_scope"},"state")
            if state=="refuted_in_scope":refuted.append(p)
            elif state in UNAVAILABLE_STATES:missing.append(p)
        for q in r["requires"]:
            if results[q]["state"]!="support_available":blocked.append(q)
        state="support_unavailable" if refuted or blocked else "support_pending" if missing else "support_available"
        results[k]={"state":state,"refuted_premises":refuted,"missing_premises":missing,
                    "unavailable_dependencies":blocked,"conclusion_truth":"not_assessed",
                    "conclusion":r["conclusion"]}
    return results
def grounded(nodes,attacks):
    require(isinstance(nodes,list) and 1<=len(nodes)<=100 and all(isinstance(n,str) for n in nodes) and len(set(nodes))==len(nodes),"nodes")
    require(isinstance(attacks,list) and len(attacks)<=1000 and all(isinstance(a,list) and len(a)==2 and set(a)<=set(nodes) for a in attacks),"attacks")
    incoming={n:set() for n in nodes}
    for a,b in attacks:incoming[b].add(a)
    accepted=set();steps=[]
    for _ in range(len(nodes)+1):
        next_set={n for n in nodes if all(incoming[a]&accepted for a in incoming[n])}
        require(accepted<=next_set,"nonmonotone grounded iteration")
        if next_set==accepted:break
        steps.append(sorted(next_set-accepted));accepted=next_set
    else:raise ValueError("grounded convergence")
    rejected={b for a,b in attacks if a in accepted}
    require(not accepted&rejected,"grounded conflict")
    return {"accepted":sorted(accepted),"rejected":sorted(rejected),"undecided":sorted(set(nodes)-accepted-rejected),"iterations":steps,
            "interpretation":"formal acceptability in the declared attack graph, not scientific truth"}
def evaluate(journal,reports):
    idx=replay(journal,reports)
    states={};snapshots=[];changes=[];prior={}
    for event in journal["events"]:
        states[event["claim_id"]]=event["state"]
        current=evaluate_support(RULES,states)
        for k,r in sorted(current.items()):
            old=prior.get(k,{}).get("state")
            if old!=r["state"]:
                changes.append({"sequence":event["sequence"],"event_sha256":event["event_sha256"],
                                "argument":k,"previous":old,"current":r["state"]})
        snapshots.append({"sequence":event["sequence"],"event_sha256":event["event_sha256"],"arguments":current})
        prior=current
    attacks={k:grounded(**v) for k,v in ATTACK_FIXTURES.items()}
    cycle=False
    try:validate_rules({"a":{"premises":[],"requires":["b"],"conclusion":"A"},"b":{"premises":[],"requires":["a"],"conclusion":"B"}})
    except ValueError:cycle=True
    checks={
        "cycle_detected":cycle,
        "zero_initial_pending":snapshots[0]["arguments"]["zero_candidate"]["state"]=="support_pending",
        "zero_later_unavailable":prior["zero_candidate"]["state"]=="support_unavailable",
        "adjusted_available":prior["adjusted_route"]["state"]=="support_available",
        "raw_unavailable":prior["raw_route"]["state"]=="support_unavailable",
        "dependent_unavailable":prior["contrast_route"]["state"]=="support_unavailable",
        "prediction_available":prior["predictive_route"]["state"]=="support_available",
        "interval_dependency_unavailable":prior["joint_route"]["state"]=="support_unavailable",
        "no_truth_promotion":all(r["conclusion_truth"]=="not_assessed" for s in snapshots for r in s["arguments"].values()),
        "rare_revision":prior["rare_route"]["state"]=="support_available" and snapshots[3]["arguments"]["rare_route"]["state"]=="support_pending",
        "mutual_undecided":attacks["mutual_disagreement"]["undecided"]==["a","b"],
        "defense_chain":attacks["defense_chain"]["accepted"]==["a","c"] and attacks["defense_chain"]["rejected"]==["b"],
        "self_attack_undecided":attacks["self_attack"]["undecided"]==["a"]
    }
    payload={"schema":SCHEMA,"journal_tip":journal["tip_sha256"],"index_sha256":idx["index_sha256"],
             "rules":RULES,"rules_sha256":digest(RULES),"snapshots":snapshots,"changes":changes,
             "opposition_fixtures":ATTACK_FIXTURES,"opposition_results":attacks,
             "checks":checks,"checks_total":len(checks),"checks_passed":sum(checks.values()),
             "status":"pass" if all(checks.values()) else "fail","publication_state":"not_reviewed",
             "scientific_truth_adjudication":"not_performed"}
    return {**payload,"report_sha256":digest(payload)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("pontius","norris","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    try:
        require(all(p.stat().st_size<=100000 for p in (a.pontius,a.norris)),"input limit")
        reports=reports_for(json.loads(a.pontius.read_text()),json.loads(a.norris.read_text()))
        journal=construct(reports);r=evaluate(journal,reports)
        files={"report.json":json_bytes(r),"journal.json":json_bytes(journal)}
        for k,v in reports.items():files["evidence/"+k+".json"]=json_bytes(v)
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in sorted(files.items())},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({"checks_total":r["checks_total"],"checks_passed":r["checks_passed"],"status":r["status"],"snapshots":len(r["snapshots"]),"changes":len(r["changes"]),"final":{k:v["state"] for k,v in r["snapshots"][-1]["arguments"].items()},"opposition":r["opposition_results"],"report_sha256":r["report_sha256"]}))
        return 0 if r["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError) as e:
        print("DIALECTICA: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
