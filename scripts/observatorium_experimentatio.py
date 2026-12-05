"""EXPERIMENTATIO: fixed synthetic Bernoulli protocol design and simulation.
Civil statistical teaching benchmark only; no real-world experiments or deployment.
"""
import argparse,json,math,platform,random,sys
from fractions import Fraction as F
from pathlib import Path
from observatorium_epistemologia import reports_for,construct
from observatorium_inventio import evaluate as inventio
from observatorium_falsificatio import tail
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.experimentatio.v1"
P0=F(1,100);P1=F(1,10);ALPHA=F(1,20);POWER=F(4,5)
BUDGETS=(10,60)
REPLICATES=10000
SEED=20261206
MC_TOLERANCE=F(1,50)
def design(max_n):
    require(type(max_n) is int and max_n in BUDGETS,"fixed synthetic budget")
    rows=[]
    for n in range(1,max_n+1):
        # Smallest critical count with size <= alpha; n+1 means never reject.
        k=next((k for k in range(n+1) if tail(k,n,P0,"upper")<=ALPHA),n+1)
        size=tail(k,n,P0,"upper") if k<=n else F(0)
        power=tail(k,n,P1,"upper") if k<=n else F(0)
        rows.append({"n":n,"critical_count":k,"size":str(size),"power":str(power),
                     "meets_targets":size<=ALPHA and power>=POWER})
    feasible=next((r for r in rows if r["meets_targets"]),None)
    payload={"schema":SCHEMA,"origin":"synthetic_educational_bernoulli",
             "null_rate":str(P0),"alternative_rate":str(P1),"alpha_max":str(ALPHA),
             "power_min":str(POWER),"budget_trials":max_n,"selection":"first feasible fixed n; smallest nonrandomized upper-tail critical count",
             "stop_rule":"fixed sample size; no interim stopping or extension",
             "assumptions":"independent Bernoulli draws with constant specified rate; simple hypotheses only",
             "design_candidates":rows,"selected":feasible,
             "state":"ready_for_synthetic_simulation" if feasible else "infeasible_under_budget",
             "simulation":{"replicates_per_rate":REPLICATES,"seed":SEED,"absolute_frequency_tolerance":str(MC_TOLERANCE)}}
    return {**payload,"protocol_sha256":digest(payload)}
def execute(protocol):
    require(isinstance(protocol,dict) and protocol==design(protocol["budget_trials"]),"protocol differs from fixed design")
    if protocol["selected"] is None:
        return {"protocol_sha256":protocol["protocol_sha256"],"state":"not_executed_infeasible",
                "simulation_draws":0,"results":[]}
    n=protocol["selected"]["n"];k=protocol["selected"]["critical_count"];results=[]
    for i,(p,key) in enumerate(((P0,"size"),(P1,"power"))):
        rng=random.Random(SEED+i)
        rejected=sum(sum(rng.randrange(p.denominator)<p.numerator for _ in range(n))>=k for _ in range(REPLICATES))
        frequency=F(rejected,REPLICATES);expected=F(protocol["selected"][key])
        results.append({"rate":str(p),"metric":key,"replicates":REPLICATES,"rejections":rejected,
                        "simulated_frequency":float(frequency),"exact_probability":float(expected),
                        "absolute_difference":float(abs(frequency-expected)),
                        "within_fixed_tolerance":abs(frequency-expected)<=MC_TOLERANCE})
    return {"protocol_sha256":protocol["protocol_sha256"],"state":"synthetic_simulation_completed",
            "simulation_draws":2*REPLICATES*n,"results":results}
def evaluate(journal,reports):
    inv=inventio(journal,reports);require(inv["status"]=="pass","upstream replay failure")
    task=next(t for t in inv["research_tasks"] if t["id"]=="rare-rate-discrimination")
    require(task["candidates"]==["rate_1pct","rate_10pct"],"hypothesis binding")
    protocols=[design(n) for n in BUDGETS];runs=[execute(p) for p in protocols]
    chosen=protocols[1]["selected"]
    require(chosen is not None,"expected feasible synthetic design")
    checks={
        "infeasible_budget_preserved":protocols[0]["selected"] is None and runs[0]["simulation_draws"]==0,
        "feasible_budget":chosen["n"]<=BUDGETS[1],
        "size_bound":F(chosen["size"])<=ALPHA,
        "power_bound":F(chosen["power"])>=POWER,
        "minimal_n":not any(r["meets_targets"] for r in protocols[1]["design_candidates"] if r["n"]<chosen["n"]),
        "minimal_critical_count":chosen["critical_count"]>0 and tail(chosen["critical_count"]-1,chosen["n"],P0,"upper")>ALPHA,
        "protocol_binding":all(p["protocol_sha256"]==r["protocol_sha256"] for p,r in zip(protocols,runs)),
        "simulation_size":runs[1]["simulation_draws"]==2*REPLICATES*chosen["n"],
        "simulation_agreement":all(r["within_fixed_tolerance"] for r in runs[1]["results"]),
        "fixed_stopping":all(p["stop_rule"].startswith("fixed sample size") for p in protocols),
        "task_provenance":bool(task["journal_events"]),
        "all_designs_retained":len(protocols[0]["design_candidates"])+len(protocols[1]["design_candidates"])==70
    }
    payload={"schema":SCHEMA,"origin":"synthetic_educational_bernoulli","runtime":platform.python_version(),
             "inventio_sha256":inv["report_sha256"],"journal_tip":journal["tip_sha256"],"task_id":task["id"],
             "protocols":protocols,"runs":runs,"checks":checks,"checks_total":len(checks),"checks_passed":sum(checks.values()),
             "status":"pass" if all(checks.values()) else "fail","real_experiment":"not_performed",
             "publication_state":"not_reviewed"}
    return {**payload,"report_sha256":digest(payload)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("pontius","norris","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    try:
        require(all(p.stat().st_size<=100000 for p in (a.pontius,a.norris)),"input limit")
        reports=reports_for(json.loads(a.pontius.read_text()),json.loads(a.norris.read_text()))
        journal=construct(reports);r=evaluate(journal,reports)
        files={"report.json":json_bytes(r),"protocols.json":json_bytes(r["protocols"]),"journal.json":json_bytes(journal)}
        for k,v in reports.items():files["evidence/"+k+".json"]=json_bytes(v)
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in sorted(files.items())},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({"checks_total":r["checks_total"],"checks_passed":r["checks_passed"],"status":r["status"],
                          "plans":[{"budget":p["budget_trials"],"selected":p["selected"],"state":p["state"],"protocol_sha256":p["protocol_sha256"]} for p in r["protocols"]],
                          "runs":r["runs"],"report_sha256":r["report_sha256"]}))
        return 0 if r["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError) as e:
        print("EXPERIMENTATIO: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
