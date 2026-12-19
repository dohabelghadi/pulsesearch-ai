"""Evaluate local labeled CSV. Live LLM requires explicit --model live consent."""
import argparse
import csv
import json
from pathlib import Path
from collections import Counter
from backend.services.demo import classify
from backend.config import settings
LABELS=["positive","neutral","negative"]

def metrics(gold,pred):
    labels={}
    for label in LABELS:
        tp=sum(a==b==label for a,b in zip(gold,pred))
        fp=sum(b==label and a!=label for a,b in zip(gold,pred))
        fn=sum(a==label and b!=label for a,b in zip(gold,pred))
        pr=tp/(tp+fp) if tp+fp else 0
        re=tp/(tp+fn) if tp+fn else 0
        labels[label]={"precision":pr,"recall":re,"f1":2*pr*re/(pr+re) if pr+re else 0,"support":gold.count(label)}
    keys=LABELS+["unknown"]
    return {"samples":len(gold),"accuracy":sum(a==b for a,b in zip(gold,pred))/len(gold),
            "macro_f1":sum(d["f1"] for d in labels.values())/len(LABELS),
            "per_class":labels,"confusion_matrix":{"rows":LABELS,"columns":keys,"counts":[[sum(a==i and b==j for a,b in zip(gold,pred)) for j in keys] for i in LABELS]}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,default=Path(__file__).parent/"synthetic_labels.csv")
    p.add_argument("--model",choices=["baseline","live"],default="baseline")
    p.add_argument("--topic",default="general discussion")
    p.add_argument("--output",type=Path,default=Path("evaluation/baseline_results.json"))
    args=p.parse_args()
    with args.input.open(encoding="utf-8-sig") as file: rows=list(csv.DictReader(file))
    if not rows or any(r["label"] not in LABELS for r in rows):
        raise ValueError("CSV requires text, language, label; labels must be positive/neutral/negative.")
    if args.model=="live":
        if not settings.ALLOW_LIVE: raise ValueError("Explicitly enable ALLOW_LIVE and configure your own API key.")
        from backend.openai_analysis.analyzer import OpenAITweetAnalyzer
        analyzer=OpenAITweetAnalyzer()
        try:
            samples=[{"tweet_id":str(i),"tweet_text":r["text"],"source_language":r["language"]} for i,r in enumerate(rows)]
            labels=[]
            for i in range(0,len(samples),settings.OPENAI_BATCH_SIZE):
                labels.extend(r["sentiment"] for r in analyzer.analyze_batch(samples[i:i+settings.OPENAI_BATCH_SIZE],args.topic))
        finally: analyzer.close()
    else:
        labels=[classify(r["text"],r["language"])["sentiment"] for r in rows]
    result=metrics([r["label"] for r in rows],labels)
    result["model"]=args.model
    result["dataset"]=args.input.name
    result["qualification"]="Synthetic illustrative labels, not an independent LLM benchmark." if args.input.name=="synthetic_labels.csv" else "Interpret according to the dataset's provenance and annotation protocol."
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
