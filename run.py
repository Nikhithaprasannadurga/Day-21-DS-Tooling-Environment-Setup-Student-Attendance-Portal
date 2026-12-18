import json
from pathlib import Path
from src.attendance import load_settings,run_pipeline,run_benchmark
if __name__=="__main__":
 s=load_settings(); report=run_pipeline(s); bench=run_benchmark(s)
 Path("reports/benchmark.json").write_text(json.dumps(bench,indent=2))
 print("STUDENT ATTENDANCE PORTAL - COMPLETE")
 print(json.dumps(report,indent=2)); print("\nBENCHMARK"); print(json.dumps(bench,indent=2))
