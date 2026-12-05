"""INCERTITUDO: retrospective grouped interval evaluation on public NIST data.
No external prediction service, collection, or physical calibration.
"""
import argparse,json,math,platform,random,statistics as st,sys
from pathlib import Path
from observatorium_generalisatio import pontius_rows,norris_rows,splits
from observatorium_robustitas import train_model,predict
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.incertitudo.v1"
LEVELS=(80,90,95)
METHODS=("ols","huber")
BOOTSTRAPS=100
SEED=20261205

def groups(rows):
    g={}
    for r in rows:g.setdefault(r[1],[]).append(r)
    return g
def partition(outer_train,test):
    xs=sorted(groups(outer_train));cal=set(xs[1::2])
    fit=[r for r in outer_train if r[1] not in cal]
    calibration=[r for r in outer_train if r[1] in cal]
    sets=[set(groups(r)) for r in (fit,calibration,test)]
    require(all(sets) and not any(sets[i]&sets[j] for i,j in ((0,1),(0,2),(1,2))),"input group leakage")
    return fit,calibration
def quantile(scores,level):
    require(level in LEVELS and scores and all(math.isfinite(s) and s>=0 for s in scores),"calibration scores")
    rank=((len(scores)+1)*level+99)//100
    return {"rank":rank,"groups":len(scores),"radius":sorted(scores)[rank-1] if rank<=len(scores) else None,
            "state":"finite" if rank<=len(scores) else "unbounded_insufficient_calibration"}
def percentile(values,p):
    require(bool(values) and 0<=p<=1,"percentile")
    a=sorted(values);i=p*(len(a)-1);j=int(i)
    return a[j]+(a[min(j+1,len(a)-1)]-a[j])*(i-j)
def bootstrap(rows,degree,seed):
    g=groups(rows);xs=sorted(g);x0=xs[len(xs)//2];rng=random.Random(seed)
    values=[];failed=0
    for _ in range(BOOTSTRAPS):
        selected=rng.choices(xs,k=len(xs))
        sample=[r for x in selected for r in g[x]]
        try:
            m=train_model(sample,degree,"ols")
            v=predict(m,x0)
            require(math.isfinite(v),"nonfinite bootstrap prediction")
            values.append(v)
        except (ValueError,ArithmeticError):failed+=1
    return {"seed":seed,"attempted":BOOTSTRAPS,"successful":len(values),"failed":failed,"x":float(x0),
            "percentile_90_mean_prediction":[percentile(values,.05),percentile(values,.95)] if len(values)>=90 else None,
            "interpretation":"descriptive fitted-mean bootstrap; not observation interval or validated confidence coverage"}
def evaluate_fold(fit,cal,test,degree,method):
    model=train_model(fit,degree,method)
    require(model["converged"],"estimator failed to converge")
    cal_groups=groups(cal)
    scores=[max(abs(float(y)-predict(model,x)) for _,x,y in rs) for x,rs in sorted(cal_groups.items())]
    lo=min(x for _,x,y in fit);hi=max(x for _,x,y in fit)
    result=[]
    for level in LEVELS:
        q=quantile(scores,level);radius=q["radius"];pts=[]
        for i,x,y in test:
            mu=predict(model,x);err=abs(float(y)-mu)
            pts.append({"row":i,"x":str(x),"observed":float(y),"predicted":mu,"absolute_error":err,
                        "outside_fit_range":x<lo or x>hi,"covered":radius is None or err<=radius,
                        "lower":None if radius is None else mu-radius,"upper":None if radius is None else mu+radius})
        result.append({"nominal_percent":level,**q,"points":pts})
    return {"method":method,"calibration_scores":scores,"intervals":result}
def summarize(folds,method,level):
    rows=[];group_results=[]
    for f in folds:
        m=next(m for m in f["methods"] if m["method"]==method)
        if m["state"]!="ok":continue
        interval=next(r for r in m["intervals"] if r["nominal_percent"]==level)
        by={}
        for p in interval["points"]:
            entry={**p,"finite":interval["radius"] is not None,"width":None if interval["radius"] is None else 2*interval["radius"]}
            rows.append(entry);by.setdefault(p["x"],[]).append(entry)
        group_results.extend({"finite":g[0]["finite"],"covered":all(p["covered"] for p in g),"outside_fit_range":g[0]["outside_fit_range"]} for g in by.values())
    def coverage(items):
        return {"n":len(items),"covered":sum(p["covered"] for p in items),
                "fraction":sum(p["covered"] for p in items)/len(items) if items else None}
    finite=[r for r in rows if r["finite"]];fg=[r for r in group_results if r["finite"]]
    return {"method":method,"nominal_percent":level,"evaluated_folds":sum(any(m["method"]==method and m["state"]=="ok" for m in f["methods"]) for f in folds),
            "points_all_including_unbounded":coverage(rows),"finite_points":coverage(finite),
            "finite_groups":coverage(fg),"groups_all_including_unbounded":coverage(group_results),
            "unbounded_points":len(rows)-len(finite),"unbounded_groups":len(group_results)-len(fg),
            "finite_interpolation_points":coverage([p for p in finite if not p["outside_fit_range"]]),
            "finite_extrapolation_points":coverage([p for p in finite if p["outside_fit_range"]]),
            "mean_finite_width":st.fmean(p["width"] for p in finite) if finite else None}
def evaluate_dataset(name,rows,degree):
    folds=[]
    for k,outer_train,test in splits(rows,"blocked"):
        fit,cal=partition(outer_train,test)
        f={"fold":k,"fit_rows":[r[0] for r in fit],"calibration_rows":[r[0] for r in cal],"test_rows":[r[0] for r in test],
           "fit_groups":len(groups(fit)),"calibration_groups":len(groups(cal)),"test_groups":len(groups(test)),
           "bootstrap":bootstrap(fit,degree,SEED+int(digest([name,k])[:8],16)),"methods":[]}
        for method in METHODS:
            try:f["methods"].append({"state":"ok",**evaluate_fold(fit,cal,test,degree,method)})
            except (ValueError,ArithmeticError) as e:f["methods"].append({"state":"fit_failed","method":method,"error":type(e).__name__})
        folds.append(f)
    require(sorted(r for f in folds for r in f["test_rows"])==sorted(r[0] for r in rows),"test coverage")
    return {"name":name,"degree":degree,"rows":len(rows),"folds":folds,
            "summary":[summarize(folds,m,l) for m in METHODS for l in LEVELS]}
def evaluate(p,n):
    ds=[evaluate_dataset("Pontius",pontius_rows(p),2),evaluate_dataset("Norris",norris_rows(n),1)]
    payload={"schema":SCHEMA,"origin":"observed_reference_datasets","runtime":platform.python_version(),
             "dataset_sha256":{"Pontius":digest(p),"Norris":digest(n)},
             "protocol":{"levels_percent":list(LEVELS),"outer_folds":"blocked by exact original x",
                         "inner_split":"alternate sorted outer-training x groups; no test rows",
                         "score":"maximum absolute residual within calibration x group",
                         "rank":"ceil((n_cal_groups+1)*level/100)","unbounded":"null bounds and explicit status",
                         "bootstrap_repeats_per_fold":BOOTSTRAPS,"exchangeability":"not established; blocked design is a retrospective stress test",
                         "model_selection":"degrees fixed from earlier non-blinded GENERALISATIO"},
             "datasets":ds,"interval_fits_attempted":sum(len(f["methods"]) for d in ds for f in d["folds"]),
             "interval_fit_failures":sum(m["state"]!="ok" for d in ds for f in d["folds"] for m in f["methods"]),
             "bootstrap_attempts":sum(f["bootstrap"]["attempted"] for d in ds for f in d["folds"]),
             "bootstrap_failures":sum(f["bootstrap"]["failed"] for d in ds for f in d["folds"]),
             "publication_state":"not_reviewed","external_coverage_guarantee":"not_established"}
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
        for d in r["datasets"]:print(json.dumps({"dataset":d["name"],"calibration_groups":[f["calibration_groups"] for f in d["folds"]],"summary":d["summary"]}))
        return 0 if r["interval_fit_failures"]==0 else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError) as e:
        print("INCERTITUDO: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
