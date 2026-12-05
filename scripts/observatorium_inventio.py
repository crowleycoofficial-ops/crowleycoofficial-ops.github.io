"""INVENTIO: bounded hypothesis templates and expected information gain.
Fixed civil scientific examples; no real-world intervention or autonomous discovery.
"""
import argparse,json,math,platform,sys
from fractions import Fraction as F
from pathlib import Path
from observatorium_causalitas import distribution,prob,joint
from observatorium_epistemologia import reports_for,construct
from observatorium_dialectica import evaluate as dialectica
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.inventio.v1"
HALF=F(1,2)
def entropy(probs):
    require(all(isinstance(p,F) and p>=0 for p in probs) and sum(probs)==1,"probability vector")
    return -sum(float(p)*math.log2(float(p)) for p in probs if p)
def information(prior,likelihood):
    """I(H;O), with exact rational finite probabilities and float log2."""
    require(isinstance(prior,dict) and 2<=len(prior)<=8 and set(prior)==set(likelihood),"hypotheses")
    require(all(isinstance(p,F) and p>0 for p in prior.values()) and sum(prior.values())==1,"prior")
    keys=sorted(prior);outcomes=sorted(likelihood[keys[0]])
    require(1<=len(outcomes)<=100,"outcome count")
    for h in keys:
        row=likelihood[h]
        require(set(row)==set(outcomes) and all(isinstance(p,F) and p>=0 for p in row.values()) and sum(row.values())==1,"likelihood row")
    h0=entropy([prior[h] for h in keys]);expected=0.;rows=[]
    for o in outcomes:
        w=sum(prior[h]*likelihood[h][o] for h in keys)
        posterior={h:prior[h]*likelihood[h][o]/w for h in keys} if w else None
        if posterior:expected+=float(w)*entropy(list(posterior.values()))
        rows.append({"outcome":o,"probability":str(w),"posterior":{h:str(v) for h,v in posterior.items()} if posterior else None,
                     "eliminated_under_exact_model":[h for h in keys if posterior and posterior[h]==0]})
    gain=h0-expected
    require(-1e-12<=gain<=h0+1e-12,"information bound")
    return {"prior":{h:str(prior[h]) for h in keys},"likelihood":{h:{o:str(likelihood[h][o]) for o in outcomes} for h in keys},
            "prior_entropy_bits":h0,"expected_posterior_entropy_bits":expected,"information_gain_bits":max(0.,gain),"outcomes":rows}
def binomial_likelihood(p,n):
    require(isinstance(p,F) and 0<=p<=1 and type(n) is int and 1<=n<=60,"binomial parameters")
    return {str(k):F(math.comb(n,k))*p**k*(1-p)**(n-k) for k in range(n+1)}
def causal_options():
    names=("direct","hidden_common_cause")
    prior={h:HALF for h in names}
    observed={h:{o:F(p) for o,p in joint(distribution(h)).items()} for h in names}
    stipulated={h:binomial_likelihood(prob(distribution(h,{"X":1}),{"Y":1}),1) for h in names}
    return [{"id":"observe_xy","description":"One additional synthetic observational pair.","evaluation":information(prior,observed)},
            {"id":"stipulated_do_x1","description":"One synthetic outcome under a stipulated intervention in the toy SCM.","evaluation":information(prior,stipulated)}]
def rare_options():
    prior={"rate_1pct":HALF,"rate_10pct":HALF}
    return [{"id":f"synthetic_counts_{n}","description":f"Hypothetical independent Bernoulli count over {n} trials.",
             "evaluation":information(prior,{"rate_1pct":binomial_likelihood(F(1,100),n),"rate_10pct":binomial_likelihood(F(1,10),n)})}
            for n in (1,10,30)]
def minimum_groups(level):
    require(type(level) is int and 1<=level<=99,"level")
    return (100+(100-level)-1)//(100-level)-1
def calibration_capacity(report):
    results=[]
    for d in report["datasets"]:
        counts=[f["calibration_groups"] for f in d["folds"]]
        for level in (80,90,95):
            need=minimum_groups(level)
            results.append({"dataset":d["name"],"nominal_percent":level,"observed_groups":counts,"minimum_groups_for_finite_rank":need,
                            "additional_groups_per_fold":[max(0,need-n) for n in counts]})
    return results
def evaluate(journal,reports):
    d=dialectica(journal,reports);require(d["status"]=="pass","argument replay failure")
    events=journal["events"]
    def bind(identifier):
        return [e["event_sha256"] for e in events if e["claim_id"]==identifier]
    final=d["snapshots"][-1]["arguments"]
    unavailable=sorted(k for k,v in final.items() if v["state"]!="support_available")
    causal=causal_options();rare=rare_options();capacity=calibration_capacity(reports["incertitudo"])
    tasks=[
        {"id":"causal-discrimination","status":"historical_gap_in_synthetic_sequence","origin":"synthetic",
         "question":"Which of two stipulated SCMs explains the same observational distribution?",
         "journal_events":bind("causal-zero"),"argument":"zero_candidate",
         "candidates":["direct","hidden_common_cause"],"options":causal,
         "criterion":"Exact zero likelihood excludes a candidate only under the fixed model; positive likelihood does not prove a candidate.",
         "limits":"Equal illustrative priors; model set nonexhaustive; later stipulated intervention already resolves the historical toy ambiguity. No real intervention planned."},
        {"id":"rare-rate-discrimination","status":"hypothetical_followup","origin":"synthetic",
         "question":"How informative would different hypothetical counts be between two illustrative rates?",
         "journal_events":bind("rare-rate"),"argument":"rare_route",
         "candidates":["rate_1pct","rate_10pct"],"options":rare,
         "criterion":"Report posterior over the two candidates, without a truth decision or an invented observed count.",
         "limits":"Two point rates and equal priors stipulated, independent constant-rate trials assumed; not a fitted model or empirical event rate. Counts differ in cost."},
        {"id":"finite-interval-capacity","status":"open_methodological_gap","origin":"observed_benchmark",
         "question":"What prevents a finite grouped nominal interval under the existing calibration rank rule?",
         "journal_events":bind("pontius-interval"),"argument":"interval_route",
         "candidates":["insufficient_calibration_groups","coverage_after_expansion_unassessed"],"options":[],
         "capacity":capacity,
         "criterion":"Finite rank requires ceil((n+1)*level/100)<=n; empirical coverage remains separately unassessed.",
         "limits":"These candidate issues are not mutually exclusive; no likelihoods assigned, no EIG, and no new observations. More groups do not guarantee coverage."}
    ]
    ci=[x["evaluation"]["information_gain_bits"] for x in causal];ri=[x["evaluation"]["information_gain_bits"] for x in rare]
    checks={
        "gap_binding":all(t["journal_events"] and t["argument"] in final for t in tasks),
        "unavailable_inventory":len(unavailable)==5,
        "historical_not_new":tasks[0]["status"]=="historical_gap_in_synthetic_sequence",
        "observational_zero_information":abs(ci[0])<1e-12,
        "stipulated_intervention_informative":ci[1]>0,
        "rare_information_increases":0<ri[0]<ri[1]<ri[2]<=1,
        "rare_no_impossible_outcome":all(not o["eliminated_under_exact_model"] for x in rare for o in x["evaluation"]["outcomes"]),
        "finite_rank_boundary":minimum_groups(80)==4 and minimum_groups(90)==9 and minimum_groups(95)==19,
        "pontius_95_gap":next(x for x in capacity if x["dataset"]=="Pontius" and x["nominal_percent"]==95)["additional_groups_per_fold"]==[11]*5,
        "norris_95_gap":next(x for x in capacity if x["dataset"]=="Norris" and x["nominal_percent"]==95)["additional_groups_per_fold"]==[5]*5,
        "no_invented_empirical_likelihood":tasks[2]["options"]==[],
        "no_universal_ranking":all("limits" in t for t in tasks)
    }
    payload={"schema":SCHEMA,"journal_tip":journal["tip_sha256"],"dialectica_sha256":d["report_sha256"],
             "runtime":platform.python_version(),"unavailable_argument_routes":unavailable,"research_tasks":tasks,
             "checks":checks,"checks_total":len(checks),"checks_passed":sum(checks.values()),
             "status":"pass" if all(checks.values()) else "fail","publication_state":"not_reviewed",
             "novel_scientific_discovery":"not_established","automatic_execution":"not_enabled"}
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
        print(json.dumps({"checks_total":r["checks_total"],"checks_passed":r["checks_passed"],"status":r["status"],
                          "tasks":[{"id":t["id"],"status":t["status"],"gains":[{"id":x["id"],"bits":x["evaluation"]["information_gain_bits"]} for x in t["options"]],"capacity":t.get("capacity")} for t in r["research_tasks"]],
                          "report_sha256":r["report_sha256"]}))
        return 0 if r["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError) as e:
        print("INVENTIO: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
