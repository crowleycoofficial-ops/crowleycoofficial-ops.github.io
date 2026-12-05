"""EXPERIMENTUM: synthetic linear uncertainty benchmark, not an article reproduction.
Fixed civil metrology model; no external workbook execution or acquisition.
"""
import argparse,json,math,random,re,statistics,sys,platform
from fractions import Fraction
from pathlib import Path
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.experimentum.v1"
SAMPLES=20000
SEED=20261205
FIELDS=("x","z","ux","uz","a","b","rho","expected_mean","expected_variance")
MODEL="y = a*x + b*z"
def number(s):
    require(isinstance(s,str) and re.fullmatch(r"-?\d{1,6}(?:\.\d{1,9})?",s),"bounded decimal string")
    return Fraction(s)
def validate(data):
    require(set(data)=={"schema","origin","unit","cases"} and data["schema"]=="observatorium.experimentum.dataset.v1" and data["origin"]=="synthetic_reference_cases" and data["unit"]=="arbitrary_consistent_unit","dataset contract")
    cases=data["cases"];require(isinstance(cases,list) and 1<=len(cases)<=20,"case count")
    ids=set()
    for c in cases:
        require(set(c)=={"id",*FIELDS},"case fields")
        k=c["id"];require(isinstance(k,str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,50}",k) and k not in ids,"case id")
        ids.add(k)
        q={k:number(c[k]) for k in FIELDS}
        require(all(abs(q[k])<=1000 for k in ("x","z","a","b","ux","uz")),"parameter bound")
        require(q["ux"]>=0 and q["uz"]>=0 and -1<=q["rho"]<=1 and q["expected_variance"]>=0,"uncertainty/correlation")
    return cases
def exact(q):
    a,b,x,z,ux,uz,rho=[q[k] for k in ("a","b","x","z","ux","uz","rho")]
    return a*x+b*z,(a*ux)**2+(b*uz)**2+2*a*b*rho*ux*uz
def floating(q):
    a,b,x,z,ux,uz,rho=[float(q[k]) for k in ("a","b","x","z","ux","uz","rho")]
    # Equivalent nonnegative factorization of correlated linear variance.
    v=math.fsum([(a*ux+b*uz*rho)**2,(b*uz)**2*(1-rho*rho)])
    return a*x+b*z,v
def simulate(q,seed):
    a,b,x,z,ux,uz,rho=[float(q[k]) for k in ("a","b","x","z","ux","uz","rho")]
    rng=random.Random(seed); orth=math.sqrt(max(0.0,1-rho*rho))
    samples=[]
    for _ in range(SAMPLES):
        g=rng.gauss(0,1);h=rng.gauss(0,1)
        samples.append(a*(x+ux*g)+b*(z+uz*(rho*g+orth*h)))
    return statistics.fmean(samples),statistics.stdev(samples)
def evaluate(c):
    q={k:number(c[k]) for k in FIELDS}
    em,ev=exact(q);fm,fv=floating(q);u=math.sqrt(float(ev))
    seed=SEED+int(digest(c["id"])[:8],16)
    mm,mu=simulate(q,seed)
    x,z,a,b=[float(q[k]) for k in ("x","z","a","b")]
    step=0.01
    fn=lambda x,z:a*x+b*z
    sx=(fn(x+step,z)-fn(x-step,z))/(2*step)
    sz=(fn(x,z+step)-fn(x,z-step))/(2*step)
    # Sensitivity of the linear variance to the correlation coefficient.
    slope=2*q["a"]*q["b"]*q["ux"]*q["uz"]
    checks={
        "exact_reference_mean":em==q["expected_mean"],
        "exact_reference_variance":ev==q["expected_variance"],
        "float_mean":math.isclose(fm,float(em),rel_tol=1e-12,abs_tol=1e-10),
        "float_variance":math.isclose(fv,float(ev),rel_tol=1e-12,abs_tol=1e-10),
        "sensitivity_x":math.isclose(sx,a,rel_tol=1e-8,abs_tol=1e-7),
        "sensitivity_z":math.isclose(sz,b,rel_tol=1e-8,abs_tol=1e-7),
        "monte_carlo_mean":abs(mm-float(em))<=max(1e-9,5*u/math.sqrt(SAMPLES)),
        "monte_carlo_std":abs(mu-u)<=max(1e-9,0.03*u),
    }
    return {"id":c["id"],"mean_exact":str(em),"variance_exact":str(ev),"standard_uncertainty":u,
            "float_variance":fv,"float_variance_absolute_error":abs(fv-float(ev)),
            "monte_carlo":{"seed":seed,"samples":SAMPLES,"mean":mm,"std":mu,"mean_absolute_error":abs(mm-float(em)),
                           "std_absolute_error":abs(mu-u),"std_relative_error":abs(mu-u)/u if u else None},
            "sensitivity":{"dy_dx_exact":str(q["a"]),"dy_dz_exact":str(q["b"]),"dy_dx_numeric":sx,"dy_dz_numeric":sz,
                           "dvariance_drho_exact":str(slope)},
            "checks":checks,"status":"pass" if all(checks.values()) else "fail"}
def experiment(data):
    rows=[evaluate(c) for c in validate(data)]
    result={"schema":SCHEMA,"origin":"synthetic_reference_cases","model":MODEL,
            "dataset_sha256":digest(data),"runtime":{"python":platform.python_version(),"implementation":platform.python_implementation()},
            "method":{"samples_per_case":SAMPLES,"base_seed":SEED,"mc_mean_limit":"5 standard errors; absolute floor 1e-9","mc_std_relative_limit":0.03,
                      "mc_std_absolute_floor":1e-9,"assumptions":"linear model, jointly Gaussian inputs, known covariance; arbitrary consistent units"},
            "results":rows,"checks_total":sum(len(r["checks"]) for r in rows),
            "checks_passed":sum(sum(r["checks"].values()) for r in rows),
            "status":"pass" if all(r["status"]=="pass" for r in rows) else "fail",
            "publication_reproduction":"not_performed","publication_state":"not_reviewed"}
    return {**result,"report_sha256":digest(result)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--dataset",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        require(a.dataset.stat().st_size<=100000,"dataset size")
        data=json.loads(a.dataset.read_text(encoding="utf-8"))
        report=experiment(data)
        files={"dataset.json":json_bytes(data),"report.json":json_bytes(report)}
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in sorted(files.items())},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({k:v for k,v in report.items() if k!="results"},ensure_ascii=False))
        return 0 if report["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,OverflowError) as e:
        print("EXPERIMENTUM: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
