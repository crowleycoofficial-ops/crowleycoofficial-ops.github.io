"""ROBUSTITAS: controlled perturbations of two civil NIST reference datasets.
Offline retrospective sensitivity analysis; not physical calibration or deployment.
"""
import argparse,json,math,platform,random,statistics as st,sys
from pathlib import Path
from observatorium_generalisatio import pontius_rows,norris_rows,splits,fit as exact_fit,prediction as exact_predict
from observatorium_empirica import solve
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.robustitas.v1"
SEED=20261205
METHODS=("ols","huber")
SCENARIOS={
    "clean":(1,0,0,0,0,0),
    "noise_1":(5,1,0,0,0,0),
    "noise_3":(5,3,0,0,0,0),
    "outliers_10":(5,0,.1,10,0,0),
    "outliers_20":(5,0,.2,10,0,0),
    "missing_random_20":(5,0,0,0,.2,0),
    "missing_edge_20":(1,0,0,0,.2,0),
    "x_jitter_1pct":(5,0,0,0,0,.01),
    "mixed":(5,1,.1,10,.2,0),
}
K=1.345
MAX_ITER=200

def features(x,degree):
    return [x**i for i in range(degree+1)]
def dot(a,b):return math.fsum(x*y for x,y in zip(a,b))
def weighted_fit(z,y,w,degree):
    # Scaled design, tiny fixed models. Weighted normal equations with pivoting.
    p=degree+1
    return solve([[math.fsum(wi*xi**(i+j) for wi,xi in zip(w,z)) for j in range(p)] for i in range(p)],
                 [math.fsum(wi*xi**i*yi for wi,xi,yi in zip(w,z,y)) for i in range(p)])
def train_model(rows,degree,method):
    require(method in METHODS,"method")
    xs=[float(x) for _,x,y in rows];ys=[float(y) for _,x,y in rows]
    require(len(set(xs))>degree,"insufficient distinct input levels")
    center=(min(xs)+max(xs))/2;scale=(max(xs)-min(xs))/2
    require(scale>0,"zero span")
    z=[(x-center)/scale for x in xs]
    A=[features(x,degree) for x in z]
    b=weighted_fit(z,ys,[1.0]*len(z),degree)
    it=0;converged=True;scale_y=None
    if method=="huber":
        r=[v-dot(a,b) for a,v in zip(A,ys)]
        med=st.median(r)
        # Fixed scale from observed training residuals, not the clean reference or test data.
        scale_y=max(st.median(abs(v-med) for v in r)/.6744897501960817,1e-12*max(1.0,max(ys)-min(ys)))
        cutoff=K*scale_y;converged=False
        for it in range(1,MAX_ITER+1):
            weights=[min(1.0,cutoff/abs(v)) if v else 1.0 for v in r]
            new=weighted_fit(z,ys,weights,degree)
            change=max(abs(v-u) for u,v in zip(b,new));b=new
            r=[v-dot(a,b) for a,v in zip(A,ys)]
            if change<=1e-10*max(1.0,max(abs(v) for v in b)):
                converged=True;break
    require(all(math.isfinite(v) for v in b),"nonfinite fit")
    return {"coefficients":b,"center":center,"scale":scale,"iterations":it,"converged":converged,"residual_scale":scale_y}
def predict(m,x):
    return dot(m["coefficients"],features((float(x)-m["center"])/m["scale"],len(m["coefficients"])-1))
def metrics(r):
    require(bool(r) and all(math.isfinite(v) for v in r),"invalid residuals")
    return {"count":len(r),"rmse":math.sqrt(math.fsum(v*v for v in r)/len(r)),
            "mae":math.fsum(abs(v) for v in r)/len(r),"bias":math.fsum(r)/len(r),"max_abs":max(map(abs,r))}
def perturb(rows,degree,scenario,seed):
    require(scenario in SCENARIOS,"scenario")
    _,noise,out_frac,out_size,missing,x_noise=SCENARIOS[scenario]
    rng=random.Random(seed)
    clean=[(i,float(x),float(y)) for i,x,y in rows]
    base=train_model(clean,degree,"ols")
    sigma=max(metrics([y-predict(base,x) for i,x,y in clean])["rmse"],1e-12)
    span=max(x for _,x,y in clean)-min(x for _,x,y in clean)
    n=len(clean)
    missing_n=round(missing*n)
    if scenario=="missing_edge_20":
        drop=set(i for i,_,_ in sorted(clean,key=lambda r:(r[1],r[0]))[-missing_n:]) if missing_n else set()
    else:drop=set(rng.sample([i for i,x,y in clean],missing_n))
    kept=[r for r in clean if r[0] not in drop]
    out=set(rng.sample([i for i,x,y in kept],round(out_frac*len(kept))))
    changed=[]
    for i,x,y in kept:
        if noise:y+=rng.gauss(0,noise*sigma)
        if i in out:y+=rng.choice((-1,1))*out_size*sigma
        if x_noise:x+=rng.gauss(0,x_noise*span)
        changed.append((i,x,y))
    return changed,{"seed":seed,"reference_training_rmse":sigma,"reference_training_x_span":span,
                    "removed_rows":sorted(drop),"outlier_rows":sorted(out),"retained_rows":[r[0] for r in changed],
                    "perturbed_rows_sha256":digest(changed)}
def evaluate_dataset(name,rows,degree):
    # Degrees chosen from GENERALISATIO, not a new blinded model selection.
    folds=list(splits(rows,"blocked"))
    trials=[]
    for scenario,(repeats,*_) in SCENARIOS.items():
        for rep in range(repeats):
            results={m:[] for m in METHODS};provenance=[]
            for fold,train,test in folds:
                seed=SEED+int(digest([name,scenario,rep,fold])[:12],16)
                changed,meta=perturb(train,degree,scenario,seed)
                require(not ({r[0] for r in changed}&{r[0] for r in test}),"row leakage")
                provenance.append({"fold":fold,"test_rows":[i for i,x,y in test],**meta})
                for method in METHODS:
                    try:
                        model=train_model(changed,degree,method)
                        r=[float(y)-predict(model,x) for _,x,y in test]
                        results[method].append({"fold":fold,"status":"ok" if model["converged"] else "not_converged",
                             "iterations":model["iterations"],"residual_scale":model["residual_scale"],
                             "residuals":[{"row":i,"residual":v} for (i,x,y),v in zip(test,r)]})
                    except (ValueError,ArithmeticError) as e:
                        results[method].append({"fold":fold,"status":"fit_failed","error":type(e).__name__})
            summary={}
            for method,items in results.items():
                successful=[f for f in items if f["status"]=="ok"]
                r=[v["residual"] for f in successful for v in f["residuals"]]
                complete=len(successful)==len(folds)
                summary[method]={"successful_folds":len(successful),"metrics":metrics(r) if complete else None,"folds":items}
            trials.append({"scenario":scenario,"repeat":rep,"perturbations":provenance,"methods":summary})
    summaries=[]
    baselines={m:trials[0]["methods"][m]["metrics"] for m in METHODS}
    for scenario in SCENARIOS:
        ts=[t for t in trials if t["scenario"]==scenario]
        per={}
        for m in METHODS:
            successful=[t["methods"][m]["metrics"]["rmse"] for t in ts if t["methods"][m]["metrics"] is not None]
            median=st.median(successful) if successful else None
            base=baselines[m]["rmse"] if baselines[m] else None
            per[m]={"complete_repeats":len(successful),"planned_repeats":len(ts),"median_rmse":median,
                    "worst_rmse":max(successful) if successful else None,
                    "median_ratio_to_clean":median/base if median is not None and base else None}
        paired=[t for t in ts if all(t["methods"][m]["metrics"] is not None for m in METHODS)]
        per["paired_repeats"]=len(paired)
        per["huber_lower_rmse_repeats"]=sum(t["methods"]["huber"]["metrics"]["rmse"]<t["methods"]["ols"]["metrics"]["rmse"] for t in paired)
        summaries.append({"scenario":scenario,**per})
    # Check unperturbed floating OLS against the prior exact rational solution.
    differences=[]
    for fold,train,test in folds:
        exact=exact_fit(train,degree);flt=train_model(train,degree,"ols")
        differences.extend(abs(predict(flt,x)-float(exact_predict(exact,x))) for _,x,y in test)
    tolerance=1e-9*max(1.0,max(float(y) for _,x,y in rows)-min(float(y) for _,x,y in rows))
    return {"name":name,"degree":degree,"rows":len(rows),"summary":summaries,"trials":trials,
            "numeric_reference":{"max_abs_prediction_difference":max(differences),"tolerance":tolerance,"pass":max(differences)<=tolerance}}
def evaluate(p,n):
    datasets=[evaluate_dataset("Pontius",pontius_rows(p),2),evaluate_dataset("Norris",norris_rows(n),1)]
    attempted=sum(len(t["methods"][m]["folds"]) for d in datasets for t in d["trials"] for m in METHODS)
    failures=sum(f["status"]!="ok" for d in datasets for t in d["trials"] for m in METHODS for f in t["methods"][m]["folds"])
    payload={"schema":SCHEMA,"origin":"observed_reference_data_with_synthetic_training_perturbations",
             "dataset_sha256":{"Pontius":digest(p),"Norris":digest(n)},"runtime":platform.python_version(),
             "protocol":{"base_seed":SEED,"scenarios":{k:list(v) for k,v in SCENARIOS.items()},
             "scenario_fields":["repeats","response_noise_sigma","outlier_fraction","outlier_size_sigma","missing_fraction","input_noise_fraction_of_span"],
             "split":"five blocked folds by original exact input values; unchanged validation",
             "huber_k":K,"huber_scale":"fixed training OLS residual MAD","max_iterations":MAX_ITER},
             "datasets":datasets,"fits_attempted":attempted,"nonconverged_or_failed_fits":failures,
             "status":"pass" if all(d["numeric_reference"]["pass"] for d in datasets) else "fail",
             "physical_validation":"not_performed","publication_state":"not_reviewed"}
    return {**payload,"report_sha256":digest(payload)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("pontius","norris","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    try:
        require(all(p.stat().st_size<=100000 for p in (a.pontius,a.norris)),"input limit")
        r=evaluate(json.loads(a.pontius.read_text()),json.loads(a.norris.read_text()))
        files={"report.json":json_bytes(r)}
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in files.items()},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({k:v for k,v in r.items() if k!="datasets"}))
        for d in r["datasets"]:print(json.dumps({"dataset":d["name"],"numeric_reference":d["numeric_reference"],"summary":d["summary"]}))
        return 0 if r["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError) as e:
        print("ROBUSTITAS: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
