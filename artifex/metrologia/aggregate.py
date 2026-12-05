"""METROLOGIA: aggregate exact, separate measurements; do not combine unlike scores."""
import hashlib,json,math,statistics,sys
from pathlib import Path
from collections import Counter

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def latency(rows):
    t=[r["seconds"] for r in rows]
    return {"count":len(t),"median_seconds":statistics.median(t),"min_seconds":min(t),"max_seconds":max(t)}

def main():
    prior,cert,retrieval,out=map(Path,sys.argv[1:])
    a=json.loads(prior.read_text());b=json.loads(cert.read_text());c=json.loads(retrieval.read_text())
    assert a["schema"]=="oculus.disciplina.v1" and b["schema"]=="oculus.certitudo.v1" and c["schema"]=="oculus.metrologia.retrieval.v1"
    assert digest(prior)==b["prior_report_sha256"]
    assert a["artifact_sha256"]["adapter_model.safetensors"]==b["adapter_sha256"]
    assert len(b["base"])==len(b["adapted"])==b["cases"]==8
    for name in ("base","adapted"):
        rows=b[name]
        assert len({r["id"] for r in rows})==len(rows)
    assert [r["id"] for r in b["base"]]==[r["id"] for r in b["adapted"]]
    nll0,nll1=a["before"]["nll"],a["after"]["nll"]
    result={
      "schema":"oculus.metrologia.v1",
      "source_sha256":{"disciplina":digest(prior),"certitudo":digest(cert),"retrieval":digest(retrieval)},
      "training":{"parameters":a["total_parameters"],"trainable":a["trainable_parameters"],"trainable_fraction":a["trainable_parameters"]/a["total_parameters"],"seconds":a["train_seconds"],"nll_before":nll0,"nll_after":nll1,"relative_nll_change":(nll1-nll0)/nll0,"perplexity_before":math.exp(nll0),"perplexity_after":math.exp(nll1)},
      "grounded_generation":{"cases_per_model":b["cases"],"scores":b["summary"],"base_latency":latency(b["base"]),"adapted_latency":latency(b["adapted"]),"precision":"FP32 PyTorch CPU"},
      "retrieval":{"metrics":c["metrics"],"timings":c["timings"],"data":c["data"],"environment":c["environment"]},
      "promotion":"blocked-manual-review-required",
      "limitations":["Separate measurements, not a single intelligence score.","Retrieval and neural generation perform different tasks; latency ratios are not speedups of equivalent workloads.","No combined RAG generation measured, no energy or Chromebook measurements.","No inference API cost in these local tests; hardware, storage, network and CI resource use are nonzero."]
    }
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("METROLOGIA_SUMMARY",json.dumps({"training":result["training"],"grounded_generation":result["grounded_generation"],"retrieval":c["metrics"]}))
if __name__=="__main__":
    main()
