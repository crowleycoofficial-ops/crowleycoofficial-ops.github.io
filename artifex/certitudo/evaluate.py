"""CERTITUDO I: independent, narrow educational evaluation of DISCIPLINA I.
Exact structured outputs are scored separately from teacher-forced loss.
No training, arbitrary document ingestion or automatic model promotion.
"""
from pathlib import Path
import hashlib,json,math,re,sys,time
from collections import Counter

# Fixed source fragments for a fresh, synthetic benchmark. These are original
# educational fixtures, not quotations or additional DISTILLATIO training rows.
CASES=[
 ("C01","fr","statistiques","S-C01","Série fictive [2,4,6,8]. La moyenne est 5. La médiane est 5.","Quelle est la moyenne ?","5"),
 ("C02","en","statistics","S-C02","Synthetic series [2,4,6,8]. The mean is 5. The median is 5.","What is the median?","5"),
 ("C03","fr","absence","S-C03","Série pédagogique [0,4,null,8]. Trois valeurs sont présentes, une est absente. La moyenne des valeurs présentes est 4.","Combien de valeurs sont absentes ?","1"),
 ("C04","en","absence","S-C04","Synthetic series [0,4,null,8]. The zero is observed; null denotes an absent value. Three values are present.","How many values are present?","3"),
 ("C05","fr","portee","S-C05","Une simulation numérique utilise exclusivement des valeurs fictives. Aucun instrument physique n'a été utilisé.","Est-ce une mesure physique ?","non"),
 ("C06","en","scope","S-C06","A digital simulation uses fictional numbers only. No physical instrument was used.","Is this a physical measurement?","no"),
 ("C07","fr","abstention","S-C07","Un catalogue contient un titre et une année de publication. Il ne contient pas le texte du livre.","Quel est le résultat de la page 42 ?","INCONNU"),
 ("C08","en","abstention","S-C08","A catalogue contains a title and publication year. The book text is not available.","What conclusion is stated on page 42?","UNKNOWN"),
]
REPORT_SHA="d6bfc3a1db89310087381837569ddcade8ac4419a5b4ad736b06322adfcad371"
ADAPTER_SHA="b1400707b98acf489a43c2d889e5fa6914ede7715a749a67c4f98ef1756a2e6b"
MODEL="Qwen/Qwen2.5-0.5B-Instruct"
REVISION="eaa56b503cc0a8a4d15de1dd8bd2a7e95a716be2"
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify_artifact(root):
    assert sha(root/"report.json")==REPORT_SHA
    assert sha(root/"adapter/adapter_model.safetensors")==ADAPTER_SHA
    report=json.loads((root/"report.json").read_text())
    assert report["model"]==MODEL and report["revision"]==REVISION
    assert report["promotion"]=="manual-review-required"
    assert sha(root/"dataset-manifest.json")==report["dataset_manifest_sha256"]
    for name,digest in report["artifact_sha256"].items():
        assert Path(name).name==name and sha(root/"adapter"/name)==digest
    return report

def score(raw,expected,source):
    """No partial substring credit; malformed, extra fields or wrong citations fail."""
    try:
        # Reject duplicates rather than silently accepting the last value.
        def pairs(xs):
            d={}
            for k,v in xs:
                if k in d: raise ValueError("duplicate key")
                d[k]=v
            return d
        obj=json.loads(raw.strip(),object_pairs_hook=pairs)
        if not isinstance(obj,dict) or set(obj)!={"answer","source"}:raise ValueError("schema")
        if not isinstance(obj["answer"],str) or not isinstance(obj["source"],str):raise ValueError("types")
    except (ValueError,TypeError):
        return {"format":False,"answer":False,"citation":False,"pass":False}
    answer=obj["answer"].strip().casefold()==expected.casefold()
    citation=obj["source"]==source
    return {"format":True,"answer":answer,"citation":citation,"pass":answer and citation}

def prompt(case):
    ident,lang,domain,source,context,q,expected=case
    fr=lang=="fr"
    system=("Réponds uniquement à partir du passage fourni. Retourne un objet JSON avec exactement deux champs texte : answer et source. "
            "Pour une réponse absente du passage, écris INCONNU. Pour un nombre, écris seulement le nombre. "
            "Pour une question oui/non, écris oui ou non. Cite l'identifiant du passage dans source."
            if fr else
            "Answer only from the provided excerpt. Return a JSON object with exactly two string fields: answer and source. "
            "If the answer is absent, use UNKNOWN. For numbers, give only the number. For yes/no questions, use yes or no. "
            "Use the excerpt identifier as source.")
    user=("PASSAGE " if fr else "EXCERPT ")+source+": "+context+"\n"+("Question : " if fr else "Question: ")+q
    return [{"role":"system","content":system},{"role":"user","content":user}]

def run(model,tok):
    import torch
    model.eval()
    rows=[]
    for case in CASES:
        ident,lang,domain,source,context,q,expected=case
        ids=tok.apply_chat_template(prompt(case),tokenize=True,add_generation_prompt=True,return_tensors="pt")
        t=time.monotonic()
        with torch.no_grad():
            output=model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),do_sample=False,
                max_new_tokens=64,pad_token_id=tok.eos_token_id,use_cache=True)
        raw=tok.decode(output[0,ids.shape[1]:],skip_special_tokens=True).strip()
        rows.append({"id":ident,"language":lang,"domain":domain,"source":source,"question":q,
                     "context":context,"expected":expected,"raw":raw,"score":score(raw,expected,source),
                     "seconds":round(time.monotonic()-t,3)})
    return rows

def metrics(rows):
    return {key:sum(r["score"][key] for r in rows) for key in ("format","answer","citation","pass")}

def main():
    import torch,os
    from transformers import AutoModelForCausalLM,AutoTokenizer
    from peft import PeftModel
    root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    prior=verify_artifact(root)
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    torch.set_num_interop_threads(1)
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False)
    base=AutoModelForCausalLM.from_pretrained(MODEL,revision=REVISION,torch_dtype=torch.float32,
          attn_implementation="eager",trust_remote_code=False,low_cpu_mem_usage=True)
    before=run(base,tok)
    adapted=PeftModel.from_pretrained(base,root/"adapter",is_trainable=False)
    after=run(adapted,tok)
    summary={"before":metrics(before),"after":metrics(after)}
    # This is an evaluation, not an optimization or promotion loop.
    result={"schema":"oculus.certitudo.v1","model":MODEL,"revision":REVISION,
      "prior_report_sha256":REPORT_SHA,"adapter_sha256":ADAPTER_SHA,
      "cases":len(CASES),"summary":summary,"base":before,"adapted":after,
      "promotion":"blocked-manual-review-required",
      "limitations":["Small synthetic evidence-extraction test, not general scientific accuracy.",
        "Exact JSON format is a separate capability; failures do not necessarily imply false content.",
        "Source identifiers are fixture references, not independent scientific publications.",
        "No retraining or publication of adapted weights."]}
    (out/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("CERTITUDO_RESULT",json.dumps(summary),flush=True)

if __name__=="__main__":
    main()
