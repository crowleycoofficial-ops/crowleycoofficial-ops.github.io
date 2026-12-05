"""CAUSALITAS: exact enumeration of fixed educational binary SCMs.
Synthetic civil science examples only. No causal discovery or real-world intervention design.
"""
import argparse,itertools,json,platform,sys
from fractions import Fraction as F
from pathlib import Path
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.causalitas.v1"
HALF=F(1,2);QUARTER=F(1,4)
# Structural equations are fixed in code, never loaded as executable input.
# Each tuple is (node, parent names, deterministic structural function).
MODELS={
    "confounded":({"U":HALF,"E":QUARTER},[
        ("X",("U","E"),lambda u,e:u^e),
        ("Y",("X","U"),lambda x,u:x|u)]),
    "collider":({"A":HALF,"B":HALF},[
        ("X",("A",),lambda a:a),
        ("Y",("B",),lambda b:b),
        ("S",("X","Y"),lambda x,y:x|y)]),
    "direct":({"A":HALF,"E":QUARTER},[
        ("X",("A",),lambda a:a),
        ("Y",("X","E"),lambda x,e:x^e)]),
    "hidden_common_cause":({"U":HALF,"E":QUARTER},[
        ("X",("U",),lambda u:u),
        ("Y",("U","E"),lambda u,e:u^e)]),
    "mediated":({"A":HALF,"E":QUARTER,"V":QUARTER},[
        ("X",("A",),lambda a:a),
        ("M",("X","E"),lambda x,e:x^e),
        ("Y",("M","V"),lambda m,v:m^v)])
}
def graph(exogenous,equations):
    require(isinstance(exogenous,dict) and len(exogenous)<=8,"exogenous limit")
    require(all(isinstance(p,F) and 0<=p<=1 for p in exogenous.values()),"probability")
    nodes=set(exogenous);edges=[]
    for node,parents,fn in equations:
        require(node not in nodes and set(parents)<=nodes and len(set(parents))==len(parents),"invalid DAG or equation order")
        nodes.add(node);edges.extend([p,node] for p in parents)
    return {"nodes":sorted(nodes),"edges":edges,"exogenous":sorted(exogenous)}
def worlds(model):
    exo,eq=MODELS[model];graph(exo,eq)
    for bits in itertools.product((0,1),repeat=len(exo)):
        u=dict(zip(exo,bits));w=F(1)
        for k,b in u.items():w*=exo[k] if b else 1-exo[k]
        if w:yield u,w
def evaluate_world(model,u,intervention=None):
    exo,eq=MODELS[model];intervention=intervention or {}
    require(set(u)==set(exo) and all(v in (0,1) for v in u.values()),"exogenous assignment")
    require(set(intervention)<={n for n,_,_ in eq} and all(v in (0,1) for v in intervention.values()),"intervention")
    state=dict(u)
    for node,parents,fn in eq:
        state[node]=intervention[node] if node in intervention else fn(*(state[p] for p in parents))
        require(state[node] in (0,1),"nonbinary equation")
    return state
def distribution(model,intervention=None):
    return [(evaluate_world(model,u,intervention),w) for u,w in worlds(model)]
def matches(row,event):return all(row.get(k)==v for k,v in event.items())
def prob(dist,event,given=None):
    given=given or {};den=sum((w for r,w in dist if matches(r,given)),F(0))
    require(den>0,"zero support: conditional not identified")
    return sum((w for r,w in dist if matches(r,event) and matches(r,given)),F(0))/den
def association(dist,given=None):
    given=given or {}
    require("X" not in given,"conditioning on exposure twice")
    return prob(dist,{"Y":1},{**given,"X":1})-prob(dist,{"Y":1},{**given,"X":0})
def effect(model):
    return prob(distribution(model,{"X":1}),{"Y":1})-prob(distribution(model,{"X":0}),{"Y":1})
def adjustment(dist,covariates):
    # Standardization; validity depends on the specified causal graph.
    require(len(set(covariates))==len(covariates) and not set(covariates)&{"X","Y"},"adjustment variables")
    require(all(k in dist[0][0] for k in covariates),"unknown adjustment variable")
    out=F(0)
    for bits in itertools.product((0,1),repeat=len(covariates)):
        g=dict(zip(covariates,bits));w=prob(dist,g)
        if w:out+=w*association(dist,g)
    return out
def joint(dist):
    return {f"{x}{y}":str(prob(dist,{"X":x,"Y":y})) for x,y in itertools.product((0,1),repeat=2)}
def counterfactual(model,evidence):
    # Abduction: retain the same exogenous assignment across both interventions.
    subset=[(u,w) for u,w in worlds(model) if matches(evaluate_world(model,u),evidence)]
    den=sum((w for u,w in subset),F(0));require(den>0,"impossible evidence")
    result={-1:F(0),0:F(0),1:F(0)}
    for u,w in subset:
        delta=evaluate_world(model,u,{"X":1})["Y"]-evaluate_world(model,u,{"X":0})["Y"]
        result[delta]+=w/den
    return {str(k):str(v) for k,v in result.items()}
def evaluate():
    c=distribution("confounded");s=distribution("collider")
    d=distribution("direct");h=distribution("hidden_common_cause");m=distribution("mediated")
    positivity=False
    try:adjustment(h,["U"])
    except ValueError:positivity=True
    # Controlled direct effect with mediator fixed to 0; not natural direct effect.
    controlled=prob(distribution("mediated",{"X":1,"M":0}),{"Y":1})-prob(distribution("mediated",{"X":0,"M":0}),{"Y":1})
    cf=counterfactual("confounded",{"X":0,"Y":0})
    checks={
        "all_probabilities_normalized":all(sum(w for _,w in distribution(k))==1 for k in MODELS),
        "confounded_observed":association(c)==F(3,4),
        "confounded_intervention":effect("confounded")==HALF,
        "confounder_adjustment":adjustment(c,["U"])==HALF,
        "collider_unconditioned":association(s)==0,
        "collider_selected":association(s,{"S":1})==-HALF,
        "collider_intervention":effect("collider")==0,
        "observational_equivalence":joint(d)==joint(h),
        "different_causal_effects":effect("direct")==HALF and effect("hidden_common_cause")==0,
        "positivity_failure_detected":positivity,
        "mediator_total_effect":effect("mediated")==QUARTER,
        "controlled_direct_effect":controlled==0,
        "counterfactual_conditioned":cf=={"-1":"0","0":"0","1":"1"},
        "counterfactual_population":counterfactual("confounded",{})=={"-1":"0","0":"1/2","1":"1/2"}
    }
    result={"schema":SCHEMA,"origin":"synthetic_fixed_structural_models","runtime":platform.python_version(),
            "graphs":{k:graph(*v) for k,v in MODELS.items()},
            "results":{
                "confounding":{"observational_difference":str(association(c)),"interventional_effect":str(effect("confounded")),
                               "adjusted_difference":str(adjustment(c,["U"]))},
                "selection":{"unselected_difference":str(association(s)),"selected_difference":str(association(s,{"S":1})),
                             "interventional_effect":str(effect("collider"))},
                "nonidentification":{"same_joint_xy":joint(d),"direct_effect":str(effect("direct")),"hidden_common_cause_effect":str(effect("hidden_common_cause")),
                                      "positivity_failure":positivity},
                "mediation":{"total_effect":str(effect("mediated")),"controlled_direct_effect_m0":str(controlled)},
                "counterfactual":{"conditioned_evidence":{"X":0,"Y":0},"effect_distribution":cf,
                                  "population_effect_distribution":counterfactual("confounded",{})}},
            "checks":checks,"checks_total":len(checks),"checks_passed":sum(checks.values()),
            "status":"pass" if all(checks.values()) else "fail",
            "real_world_causal_identification":"not_performed","publication_state":"not_reviewed"}
    return {**result,"report_sha256":digest(result)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        r=evaluate();files={"report.json":json_bytes(r)}
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in files.items()},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({k:v for k,v in r.items() if k!="graphs"},ensure_ascii=False))
        return 0 if r["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError) as e:
        print("CAUSALITAS: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
