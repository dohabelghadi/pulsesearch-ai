"""A direct command-line demo without a browser: python -m scripts.run_demo."""
import argparse, uuid
from backend.api.main import AnalyzeRequest
from backend.services.pipeline import run_pipeline

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--topic",default="AI")
    p.add_argument("--limit",type=int,default=30)
    args=p.parse_args()
    result=run_pipeline(AnalyzeRequest(topic=args.topic,limit=args.limit),str(uuid.uuid4()),
                        lambda stage,n,total: print(f"{stage}: {n}/{total}"))
    print(result["summary"])
    print("Run:", result["run_id"])
if __name__=="__main__": main()
