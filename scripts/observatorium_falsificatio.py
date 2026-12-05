"""FALSIFICATIO: fixed educational tests of competing hypotheses.
Exact finite SCMs and hypothetical independent Bernoulli counts, not real-world inference.
"""
import argparse,json,math,platform,sys
from fractions import Fraction as F
from pathlib import Path
from observatorium_causalitas import distribution,association,effect,adjustment,joint,prob
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.falsificatio.v1"
ALPHA=F(1,20)
BOUND=F(1,20)
EQUIV_LOW=F(2,5)
EQUIV_HIGH=F(3,5)
# Fixed illustrative fixtures, not a blinded or registered scientific study.
ZERO_CASES=((0,10),(0,58),(0,59),(0,100))
EQUIV_CASES=((10,20),(100,200),(140,200))
def tail(k,n,p,direction):
    require(type(k) is int and type(n) is int and 1<=n<=300 and 0<=k<=n,"count bounds")
    require(isinstance(p,F) and 0<=p<=1 and direction in ("lower","upper"),"probability/tail")
    r=range(k+1) if direction=="lower" else range(k,n+1)
    return sum((math.comb(n,i)*p**i*(1-p)**(n-i) for i in r),F(0))
def assess_exact(identifier,claim,values,expected):
    require(bool(values),"no compatible model")
    compatible=sorted(k for k,v in values.items() if v==expected)
    state=("not_refuted_in_scope" if len(compatible)==len(values) else
           "refuted_in_scope" if not compatible else "underdetermined")
    return {"id":identifier,"claim":claim,"expected":str(expected),
            "candidate_values":{k:str(v) for k,v in sorted(values.items())},
            "compatible_models":compatible,"state":state}
def assess_models():
    c=distribution("confounded");s=distribution("collider")
    obs=joint(distribution("direct"))
    candidates={k:effect(k) for k in ("direct","hidden_common_cause") if joint(distribution(k))==obs}
    # Additional hypothetical interventional evidence is stipulated from the direct SCM.
    interventional=prob(distribution("direct",{"X":1}),{"Y":1})
    narrowed={k:v for k,v in candidates.items() if prob(distribution(k,{"X":1}),{"Y":1})==interventional}
    return [
        assess_exact("H01","Observational contrast equals causal effect in confounded model",{"confounded":association(c)},effect("confounded")),
        assess_exact("H02","Adjustment for stipulated confounder recovers effect",{"confounded":adjustment(c,["U"])},effect("confounded")),
        assess_exact("H03","Selected contrast equals causal effect in collider model",{"collider":association(s,{"S":1})},effect("collider")),
        assess_exact("H04","Zero causal effect given observational joint distribution",candidates,F(0)),
        assess_exact("H05","Zero causal effect after stipulated interventional evidence",narrowed,F(0))]
def zero_case(k,n):
    # One-sided test H0:p >= 0.05, H1:p < 0.05; no claim that p=0.
    p=tail(k,n,BOUND,"lower")
    return {"events":k,"trials":n,"null_lower_bound":str(BOUND),"p_value":float(p),
            "decision":"evidence_below_bound" if p<=ALPHA else "inconclusive"}
def equivalence_case(k,n):
    # Exact binomial TOST for a rate in (0.4,0.6); separate point-null test.
    lower=tail(k,n,EQUIV_LOW,"upper");upper=tail(k,n,EQUIV_HIGH,"lower")
    point=min(F(1),2*min(tail(k,n,F(1,2),"lower"),tail(k,n,F(1,2),"upper")))
    eq=max(lower,upper)<=ALPHA;reject=point<=ALPHA
    return {"events":k,"trials":n,"lower_margin":str(EQUIV_LOW),"upper_margin":str(EQUIV_HIGH),
            "p_lower":float(lower),"p_upper":float(upper),"p_equivalence":float(max(lower,upper)),
            "p_point_null":float(point),"equivalence_supported":eq,"point_null_rejected":reject,
            "state":"equivalence_supported" if eq else "point_null_rejected" if reject else "inconclusive"}
def evaluate():
    protocol={"schema":SCHEMA,"origin":"synthetic_educational_fixtures","alpha":str(ALPHA),
              "rare_event_bound":str(BOUND),"equivalence_margins":[str(EQUIV_LOW),str(EQUIV_HIGH)],
              "zero_cases":[list(x) for x in ZERO_CASES],"equivalence_cases":[list(x) for x in EQUIV_CASES],
              "multiplicity":"separate illustrative tests; no familywise inference",
              "causal_candidates":["direct","hidden_common_cause"],
              "assumptions":"fixed SCMs; hypothetical independent Bernoulli trials with constant rate; no real experiment"}
    hypotheses=assess_models();z=[zero_case(*x) for x in ZERO_CASES];e=[equivalence_case(*x) for x in EQUIV_CASES]
    checks={
        "confounding_counterexample":hypotheses[0]["state"]=="refuted_in_scope",
        "adjustment_compatible":hypotheses[1]["state"]=="not_refuted_in_scope",
        "selection_counterexample":hypotheses[2]["state"]=="refuted_in_scope",
        "observational_underdetermination":hypotheses[3]["state"]=="underdetermined",
        "hypothetical_intervention_discriminates":hypotheses[4]["state"]=="refuted_in_scope",
        "small_zero_sample_inconclusive":z[0]["decision"]=="inconclusive",
        "boundary_58_inconclusive":z[1]["decision"]=="inconclusive",
        "boundary_59_below":z[2]["decision"]=="evidence_below_bound",
        "large_zero_sample_below":z[3]["decision"]=="evidence_below_bound",
        "small_equivalence_inconclusive":e[0]["state"]=="inconclusive",
        "large_equivalence_supported":e[1]["state"]=="equivalence_supported" and not e[1]["point_null_rejected"],
        "difference_not_equivalence":e[2]["state"]=="point_null_rejected" and not e[2]["equivalence_supported"]}
    result={"schema":SCHEMA,"protocol":protocol,"protocol_sha256":digest(protocol),"runtime":platform.python_version(),
            "hypotheses":hypotheses,"zero_event_tests":z,"equivalence_tests":e,"checks":checks,
            "checks_total":len(checks),"checks_passed":sum(checks.values()),
            "status":"pass" if all(checks.values()) else "fail",
            "knowledge_revision":"scoped_synthetic_results_only","publication_state":"not_reviewed"}
    return {**result,"report_sha256":digest(result)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        r=evaluate()
        files={"report.json":json_bytes(r),"protocol.json":json_bytes(r["protocol"])}
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in sorted(files.items())},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps(r,ensure_ascii=False))
        return 0 if r["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as e:
        print("FALSIFICATIO: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
