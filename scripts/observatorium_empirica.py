"""EMPIRICA: NIST Pontius observed calibration regression benchmark.
No external acquisition or operational calibration instructions. Offline statistical evaluation.
"""
import argparse,json,math,platform,re,sys
from fractions import Fraction
from pathlib import Path
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.empirica.v1"
SOURCE="https://itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Pontius.dat"
SCALE=1000000
def number(x):
    require(isinstance(x,str) and len(x)<=40 and re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d{1,2})?",x),"invalid decimal")
    return Fraction(x)
def validate(d):
    require(set(d)=={"schema","origin","source","accessed","transcription","certified","rows"} and d["schema"]=="observatorium.empirica.dataset.v1" and d["source"]==SOURCE and d["origin"]=="NIST StRD Pontius observed data","dataset contract")
    rows=d["rows"];require(isinstance(rows,list) and len(rows)==40,"40 observed rows required")
    result=[]
    for i,r in enumerate(rows):
        require(set(r)=={"row","x","y"} and type(r["row"]) is int and r["row"]==i+1,"row identity/order")
        x,y=number(r["x"]),number(r["y"])
        require(x==(i%20+1)*150000 and 0<y<3,"Pontius load grid or response")
        result.append((x/SCALE,y))
    c=d["certified"]
    require(set(c)=={"coefficients","residual_std","r_squared","sse"} and len(c["coefficients"])==3,"certified fields")
    for s in c["coefficients"]+[c["residual_std"],c["r_squared"],c["sse"]]:number(s)
    return result
def solve(a,b):
    # Rational Gaussian elimination with exact pivoting.
    m=[list(r)+[v] for r,v in zip(a,b)];n=len(b)
    for i in range(n):
        k=max(range(i,n),key=lambda j:abs(m[j][i]))
        require(m[k][i]!=0,"singular design")
        m[i],m[k]=m[k],m[i];p=m[i][i];m[i]=[v/p for v in m[i]]
        for j in range(n):
            if j!=i:
                p=m[j][i];m[j]=[v-p*w for v,w in zip(m[j],m[i])]
    return [r[-1] for r in m]
def fit(rows,degree):
    require(degree in (1,2) and len(rows)>degree,"model degree or sample size")
    p=degree+1
    return solve([[sum(x**(i+j) for x,y in rows) for j in range(p)] for i in range(p)],
                 [sum(x**i*y for x,y in rows) for i in range(p)])
def predict(b,x):return sum(v*x**i for i,v in enumerate(b))
def residuals(b,rows):return [y-predict(b,x) for x,y in rows]
def metrics(r):
    n=len(r);require(n>0,"empty residual set")
    return {"rmse":math.sqrt(float(sum(x*x for x in r)/n)),"mae":float(sum(abs(x) for x in r)/n),
            "bias":float(sum(r)/n),"max_abs":float(max(abs(x) for x in r))}
def compare_model(rows,degree):
    b=fit(rows[:20],degree);r=residuals(b,rows[20:])
    return {"degree":degree,"train_rows":list(range(1,21)),"validation_rows":list(range(21,41)),
            "coefficients_scaled":[float(v) for v in b],"validation":metrics(r),
            "validation_residuals":[{"row":21+i,"x":float(x*SCALE),"observed":float(y),"predicted":float(predict(b,x)),"residual":float(v)} for i,((x,y),v) in enumerate(zip(rows[20:],r))]}
def evaluate(data):
    rows=validate(data);b=fit(rows,2);r=residuals(b,rows);sse=sum(v*v for v in r)
    avg=sum(y for x,y in rows)/len(rows);sst=sum((y-avg)**2 for x,y in rows)
    coef=[float(v/SCALE**i) for i,v in enumerate(b)]
    actual={"b0":coef[0],"b1":coef[1],"b2":coef[2],"residual_std":math.sqrt(float(sse/37)),"r_squared":float(1-sse/sst),"sse":float(sse)}
    c=data["certified"];expected=dict(zip(("b0","b1","b2","residual_std","r_squared","sse"),[float(number(v)) for v in c["coefficients"]+[c["residual_std"],c["r_squared"],c["sse"]]]))
    comparisons={k:{"calculated":v,"certified":expected[k],"relative_error":abs(v-expected[k])/abs(expected[k]),"pass":math.isclose(v,expected[k],rel_tol=1e-10,abs_tol=0)} for k,v in actual.items()}
    models=[compare_model(rows,d) for d in (1,2)]
    improvement=1-models[1]["validation"]["rmse"]/models[0]["validation"]["rmse"]
    result={"schema":SCHEMA,"origin":"observed_reference_dataset","source":SOURCE,"dataset_sha256":digest(data),
            "runtime":platform.python_version(),"full_data":{"rows":40,"degree":2,"comparison":comparisons},
            "holdout":{"design":"first 20 rows fit; last 20 rows validation; same load levels, not external laboratory data",
                       "models":models,"quadratic_relative_rmse_reduction":improvement},
            "checks_passed":sum(v["pass"] for v in comparisons.values()),"checks_total":len(comparisons),
            "status":"pass" if all(v["pass"] for v in comparisons.values()) else "fail",
            "publication_reproduction":"not_performed","publication_state":"not_reviewed"}
    return {**result,"report_sha256":digest(result)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--dataset",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        require(a.dataset.stat().st_size<=100000,"dataset size")
        data=json.loads(a.dataset.read_text(encoding="utf-8"));report=evaluate(data)
        files={"dataset.json":json_bytes(data),"report.json":json_bytes(report)}
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in sorted(files.items())},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({"checks_total":report["checks_total"],"checks_passed":report["checks_passed"],"status":report["status"],
                          "validation":[{"degree":m["degree"],**m["validation"]} for m in report["holdout"]["models"]],
                          "quadratic_relative_rmse_reduction":report["holdout"]["quadratic_relative_rmse_reduction"],"report_sha256":report["report_sha256"]}))
        return 0 if report["status"]=="pass" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ZeroDivisionError) as e:
        print("EMPIRICA: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
