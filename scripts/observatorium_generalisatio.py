"""GENERALISATIO: grouped validation of polynomial regression on two observed NIST datasets.
Offline numerical comparison, no universal prediction or external deployment.
"""
import argparse,json,math,platform,sys
from fractions import Fraction
from pathlib import Path
from observatorium_empirica import number,validate as validate_pontius,solve
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.generalisatio.v1"
DEGREES=(0,1,2,3,5)
FOLDS=5
NORRIS="https://itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Norris.dat"
def norris_rows(data):
    require(set(data)=={"schema","origin","source","accessed","certified","rows"} and data["schema"]=="observatorium.generalisatio.dataset.v1" and data["origin"]=="NIST StRD Norris observed data" and data["source"]==NORRIS,"Norris contract")
    require(len(data["rows"])==36,"Norris row count")
    result=[]
    for i,r in enumerate(data["rows"],1):
        require(set(r)=={"row","x","y"} and type(r["row"]) is int and r["row"]==i,"row order")
        x,y=number(r["x"]),number(r["y"])
        require(0<=x<=1000 and 0<=y<=1000,"range")
        result.append((i,x,y))
    c=data["certified"]
    require(set(c)=={"coefficients","residual_std","r_squared","sse"} and len(c["coefficients"])==2,"reference fields")
    for v in c["coefficients"]+[c["residual_std"],c["r_squared"],c["sse"]]:number(v)
    return result
def pontius_rows(data):
    return [(i,x*1000000,y) for i,(x,y) in enumerate(validate_pontius(data),1)]
def fit(rows,degree):
    require(degree in DEGREES,"degree")
    xs=[x for _,x,y in rows];lo=min(xs);hi=max(xs)
    require(hi>lo and len(set(xs))>degree,"insufficient independent x levels")
    center=(lo+hi)/2;scale=(hi-lo)/2
    z=[((x-center)/scale,y) for _,x,y in rows]
    p=degree+1
    coefficients=solve([[sum(x**(i+j) for x,y in z) for j in range(p)] for i in range(p)],
                       [sum(x**i*y for x,y in z) for i in range(p)])
    return coefficients,center,scale
def prediction(model,x):
    b,center,scale=model;z=(x-center)/scale
    return sum(v*z**i for i,v in enumerate(b))
def metrics(rs):
    require(bool(rs),"empty residuals")
    return {"count":len(rs),"rmse":math.sqrt(float(sum(r*r for r in rs)/len(rs))),
            "mae":float(sum(abs(r) for r in rs)/len(rs)),"bias":float(sum(rs)/len(rs)),
            "max_abs":float(max(abs(r) for r in rs))}
def splits(rows,kind):
    xs=sorted({x for _,x,y in rows});require(len(xs)>=FOLDS*(max(DEGREES)+1)/4,"too few distinct x")
    require(kind in {"interleaved","blocked"},"split kind")
    groups=[[] for _ in range(FOLDS)]
    for i,x in enumerate(xs):
        k=i%FOLDS if kind=="interleaved" else i*FOLDS//len(xs)
        groups[k].append(x)
    for k,g in enumerate(groups):
        held=set(g);train=[r for r in rows if r[1] not in held];test=[r for r in rows if r[1] in held]
        require(bool(train) and bool(test) and not ({r[1] for r in train}&{r[1] for r in test}),"split leakage")
        yield k,train,test
def cv(rows,degree,kind):
    result=[];alltest=[];alltrain=[];inside=[];outside=[]
    for k,train,test in splits(rows,kind):
        m=fit(train,degree);lo=min(r[1] for r in train);hi=max(r[1] for r in train)
        train_r=[y-prediction(m,x) for _,x,y in train]
        test_r=[y-prediction(m,x) for _,x,y in test]
        alltest+=test_r;alltrain+=train_r
        points=[]
        for (i,x,y),r in zip(test,test_r):
            out=x<lo or x>hi
            (outside if out else inside).append(r)
            points.append({"row":i,"outside_training_range":out,"residual":float(r)})
        result.append({"fold":k,"train_rows":[i for i,x,y in train],"test_rows":[i for i,x,y in test],
                       "training_range":[float(lo),float(hi)],"train":metrics(train_r),"test":metrics(test_r),"residuals":points})
    require(sorted(i for f in result for i in f["test_rows"])==sorted(i for i,x,y in rows),"test coverage")
    a,b=metrics(alltrain),metrics(alltest)
    return {"degree":degree,"split":kind,"train_pooled":a,"test_pooled":b,
            "rmse_gap":b["rmse"]-a["rmse"],"rmse_ratio":b["rmse"]/a["rmse"] if a["rmse"] else None,
            "interpolation":metrics(inside) if inside else None,"extrapolation":metrics(outside) if outside else None,"folds":result}
def check_norris(data,rows):
    b,center,scale=fit(rows,1)
    co=[b[0]-b[1]*center/scale,b[1]/scale]
    rs=[y-prediction((b,center,scale),x) for _,x,y in rows]
    sse=sum(r*r for r in rs);mean=sum(y for _,x,y in rows)/len(rows);sst=sum((y-mean)**2 for _,x,y in rows)
    calculated=[float(v) for v in co]+[math.sqrt(float(sse/34)),float(1-sse/sst),float(sse)]
    c=data["certified"];expected=[float(number(v)) for v in c["coefficients"]+[c["residual_std"],c["r_squared"],c["sse"]]]
    return {k:{"calculated":a,"certified":b,"pass":math.isclose(a,b,rel_tol=1e-10,abs_tol=0)} for k,a,b in zip(("b0","b1","residual_std","r_squared","sse"),calculated,expected)}
def evaluate(pontius,norris):
    p,n=pontius_rows(pontius),norris_rows(norris)
    references=check_norris(norris,n)
    datasets=[]
    for name,data,rows in (("Pontius",pontius,p),("Norris",norris,n)):
        span=max(y for _,x,y in rows)-min(y for _,x,y in rows)
        evaluations=[cv(rows,d,k) for k in ("interleaved","blocked") for d in DEGREES]
        for e in evaluations:e["range_normalized_rmse"]=e["test_pooled"]["rmse"]/float(span)
        datasets.append({"name":name,"source":data["source"],"dataset_sha256":digest(data),"rows":len(rows),
                         "distinct_x":len({x for _,x,y in rows}),"evaluations":evaluations})
    payload={"schema":SCHEMA,"origin":"observed_reference_datasets","runtime":platform.python_version(),
             "protocol":{"degrees":list(DEGREES),"folds":FOLDS,"grouping":"identical exact x values kept together",
                         "scaling":"training fold only","selection":"none; compare all predefined models",
                         "range_normalization":"descriptive response range; not used in fitting"},
             "datasets":datasets,"norris_certified":references,"status":"pass" if all(r["pass"] for r in references.values()) else "fail",
             "publication_state":"not_reviewed","external_transfer":"not_performed"}
    return {**payload,"report_sha256":digest(payload)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("pontius","norris","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    try:
        require(all(p.stat().st_size<=100000 for p in (a.pontius,a.norris)),"input limit")
        report=evaluate(json.loads(a.pontius.read_text()),json.loads(a.norris.read_text()))
        files={"report.json":json_bytes(report)}
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in files.items()},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({"status":report["status"],"reference_checks":sum(r["pass"] for r in report["norris_certified"].values()),
                          "models":[{"dataset":d["name"],"degree":e["degree"],"split":e["split"],"rmse":e["test_pooled"]["rmse"],
                                     "train_rmse":e["train_pooled"]["rmse"],"extrapolation_rmse":e["extrapolation"]["rmse"] if e["extrapolation"] else None} for d in report["datasets"] for e in d["evaluations"]],
                          "report_sha256":report["report_sha256"]}))
        return 0 if report["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ZeroDivisionError,OverflowError) as e:
        print("GENERALISATIO: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
