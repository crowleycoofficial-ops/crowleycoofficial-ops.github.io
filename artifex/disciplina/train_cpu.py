"""DISCIPLINA I: bounded CPU LoRA experiment on DISTILLATIO I educational examples.
No automatic promotion, open-ended corpus ingestion, or browser deployment.
"""
import argparse, hashlib, json, math, os, random, re, time
from pathlib import Path
import torch
import transformers, peft
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, TaskType, get_peft_model

MODEL="Qwen/Qwen2.5-0.5B-Instruct"
REVISION="eaa56b503cc0a8a4d15de1dd8bd2a7e95a716be2"
SEED=1701
MAX_LEN=256
ACCUM=4
LR=2e-4

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load_split(root,name,manifest):
    path=root/(name+".jsonl")
    assert sha(path)==manifest["files"][path.name]["sha256"]
    rows=[json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(rows)==manifest["counts"][name]
    assert all(r["source"]["status"]=="reproduced-synthetic" and r["task"] in {"calculation","scope"} for r in rows)
    return rows

def encode(tokenizer,row):
    messages=row["messages"]
    assert [m["role"] for m in messages]==["system","user","assistant"]
    prefix=tokenizer.apply_chat_template(messages[:-1],tokenize=True,add_generation_prompt=True)
    full=tokenizer.apply_chat_template(messages,tokenize=True,add_generation_prompt=False)
    assert full[:len(prefix)]==prefix,(row["id"],"chat template prefix mismatch")
    assert len(prefix)<len(full)<=MAX_LEN,(row["id"],len(full))
    ids=torch.tensor([full],dtype=torch.long)
    labels=ids.clone()
    labels[:,:len(prefix)]=-100
    return {"input_ids":ids,"attention_mask":torch.ones_like(ids),"labels":labels},len(full)-len(prefix)

@torch.no_grad()
def loss_report(model,encoded):
    model.eval()
    total=0.; tokens=0; each=[]
    for row,(batch,n) in encoded:
        loss=float(model(**batch,use_cache=False).loss)
        assert math.isfinite(loss)
        total+=loss*n;tokens+=n
        each.append({"id":row["id"],"language":row["language"],"task":row["task"],"nll":loss,"assistant_tokens":n})
    mean=total/tokens
    return {"nll":mean,"perplexity":math.exp(min(mean,30)),"assistant_tokens":tokens,"examples":each}

@torch.no_grad()
def probe(model,tok,rows):
    model.eval()
    result=[]
    # One held-out calculation and one scope question per language; raw outputs
    # are kept for human evaluation, not presented as an automated accuracy score.
    for lang in ("fr","en"):
        for task in ("calculation","scope"):
            r=next(r for r in rows if r["language"]==lang and r["task"]==task)
            ids=tok.apply_chat_template(r["messages"][:-1],tokenize=True,add_generation_prompt=True,return_tensors="pt")
            started=time.monotonic()
            output=model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),do_sample=False,
                max_new_tokens=80,pad_token_id=tok.eos_token_id,use_cache=True)
            answer=tok.decode(output[0,ids.shape[1]:],skip_special_tokens=True).strip()
            result.append({"id":r["id"],"language":lang,"task":task,"answer":answer,
                "reference":r["messages"][-1]["content"],"seconds":round(time.monotonic()-started,3)})
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("dataset",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    torch.manual_seed(SEED);random.seed(SEED)
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    torch.set_num_interop_threads(1)
    manifest=json.loads((args.dataset/"manifest.json").read_text())
    assert manifest["schema"]=="oculus.distillatio.v1"
    train=load_split(args.dataset,"train",manifest)
    holdout=load_split(args.dataset,"eval",manifest)
    assert len(train)==32 and len(holdout)==16
    assert not ({r["group"] for r in train}&{r["group"] for r in holdout})
    assert not ({r["id"] for r in train}&{r["id"] for r in holdout})
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False)
    base=AutoModelForCausalLM.from_pretrained(MODEL,revision=REVISION,torch_dtype=torch.float32,
        attn_implementation="eager",trust_remote_code=False,low_cpu_mem_usage=True)
    base.config.use_cache=False
    n_layers=base.config.num_hidden_layers
    # Freeze all original weights and adapt only the last eight transformer
    # blocks to bound backward compute on a standard CPU runner.
    layers=list(range(max(0,n_layers-8),n_layers))
    cfg=LoraConfig(task_type=TaskType.CAUSAL_LM,r=8,lora_alpha=16,lora_dropout=0.,
        target_modules=["q_proj","v_proj"],layers_to_transform=layers,bias="none",
        revision=REVISION)
    model=get_peft_model(base,cfg)
    params=[p for p in model.parameters() if p.requires_grad]
    assert params and all("lora_" in name for name,p in model.named_parameters() if p.requires_grad)
    total=sum(p.numel() for p in model.parameters());trained=sum(p.numel() for p in params)
    assert 0<trained<total//100
    enc_train=[(r,encode(tok,r)) for r in train]
    enc_eval=[(r,encode(tok,r)) for r in holdout]
    print("DISCIPLINA_CONFIG",json.dumps({"total_parameters":total,"trainable_parameters":trained,"layers":layers,"threads":torch.get_num_threads()}),flush=True)
    before=loss_report(model,enc_eval)
    before_probe=probe(model,tok,holdout)
    print("DISCIPLINA_BASELINE",json.dumps({"eval_nll":before["nll"]}),flush=True)
    start_weights=[p.detach().clone() for p in params]
    optimizer=torch.optim.AdamW(params,lr=LR,weight_decay=0.01)
    order=list(range(len(enc_train)));random.Random(SEED).shuffle(order)
    history=[];started=time.monotonic()
    model.train()
    for step in range(0,len(order),ACCUM):
        group=order[step:step+ACCUM]
        denom=sum(enc_train[i][1][1] for i in group)
        optimizer.zero_grad(set_to_none=True)
        weighted=0.
        for i in group:
            _,(batch,n)=enc_train[i]
            loss=model(**batch,use_cache=False).loss
            assert torch.isfinite(loss)
            weighted+=float(loss.detach())*n
            (loss*(n/denom)).backward()
        norm=float(torch.nn.utils.clip_grad_norm_(params,1.0))
        assert math.isfinite(norm)
        optimizer.step()
        record={"step":len(history)+1,"train_nll":weighted/denom,"grad_norm":norm}
        history.append(record)
        print("DISCIPLINA_STEP",json.dumps(record),flush=True)
    seconds=time.monotonic()-started
    delta=math.sqrt(sum(float((p.detach()-old).square().sum()) for p,old in zip(params,start_weights)))
    assert math.isfinite(delta) and delta>0 and len(history)==8
    after=loss_report(model,enc_eval)
    after_probe=probe(model,tok,holdout)
    adapter=args.output/"adapter"
    model.save_pretrained(adapter,safe_serialization=True)
    assert (adapter/"adapter_model.safetensors").is_file()
    assert (adapter/"adapter_config.json").is_file()
    report={"schema":"oculus.disciplina.v1","model":MODEL,"revision":REVISION,
      "dataset_manifest_sha256":sha(args.dataset/"manifest.json"),
      "torch":torch.__version__,"transformers":transformers.__version__,"peft":peft.__version__,
      "seed":SEED,"rank":8,"alpha":16,"layers":layers,"lr":LR,"epochs":1,
      "total_parameters":total,"trainable_parameters":trained,"adapter_delta_l2":delta,
      "train_rows":len(train),"eval_rows":len(holdout),"optimizer_steps":len(history),
      "train_seconds":seconds,"history":history,"before":before,"after":after,
      "probes_before":before_probe,"probes_after":after_probe,
      "artifact_sha256":{p.name:sha(p) for p in adapter.iterdir() if p.is_file()},
      "limitations":["Tiny educational dataset; no claim of general intelligence or broad knowledge.",
        "Held-out teacher-forced loss is not factual accuracy; raw probes require human review.",
        "PyTorch FP32 comparison, not a browser ONNX benchmark.",
        "Adapter only, not merged or quantized; no deployment or promotion."],
      "promotion":"manual-review-required"}
    (args.output/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("DISCIPLINA_PASS",json.dumps({"trainable":trained,"steps":len(history),"before_nll":before["nll"],
      "after_nll":after["nll"],"delta_l2":delta,"train_seconds":seconds}),flush=True)

if __name__=="__main__":
    main()
