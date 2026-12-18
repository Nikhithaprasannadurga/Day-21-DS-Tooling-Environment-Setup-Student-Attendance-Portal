import json,time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.preprocessing import StandardScaler
REQUIRED={"student_id","student_name","class_section","attendance_date","status","minutes_late"}
STATUSES={"Present","Absent","Late"}
def load_settings(path="config/settings.json"):
 p=Path(path)
 if not p.exists(): raise FileNotFoundError(f"Settings file not found: {p}")
 try: s=json.loads(p.read_text(encoding="utf-8"))
 except json.JSONDecodeError as e: raise ValueError(f"Invalid JSON settings: {e}") from e
 if not isinstance(s.get("n_records"),int) or isinstance(s.get("n_records"),bool) or s["n_records"]<1: raise ValueError("n_records must be a positive integer")
 if not isinstance(s.get("attendance_probability"),(int,float)) or not 0<=s["attendance_probability"]<=1: raise ValueError("attendance_probability must be between 0 and 1")
 if not isinstance(s.get("benchmark_repeats"),int) or s["benchmark_repeats"]<1: raise ValueError("benchmark_repeats must be at least 1")
 return s
def generate_attendance(n_records,seed,start_date,end_date,attendance_probability):
 if not isinstance(n_records,int) or isinstance(n_records,bool) or n_records<1: raise ValueError("n_records must be a positive integer")
 if not 0<=attendance_probability<=1: raise ValueError("attendance_probability must be between 0 and 1")
 start,end=pd.Timestamp(start_date),pd.Timestamp(end_date)
 if start>end: raise ValueError("start_date must be on or before end_date")
 rng=np.random.default_rng(seed); ids=rng.integers(10001,16001,size=n_records)
 sections=rng.choice(["A","B","C","D"],size=n_records,p=[.28,.27,.25,.20])
 dates=pd.to_datetime(rng.integers(start.value//10**9,end.value//10**9+1,size=n_records),unit="s").normalize()
 u=rng.random(n_records); statuses=np.where(u<attendance_probability,"Present",np.where(u<attendance_probability+(1-attendance_probability)*.55,"Late","Absent"))
 late=np.where(statuses=="Late",rng.integers(1,46,size=n_records),0)
 return pd.DataFrame({"student_id":ids.astype("int64"),"student_name":[f"Student_{i:05d}" for i in ids],"class_section":sections,"attendance_date":dates,"status":statuses,"minutes_late":late.astype("int64")})
def validate_attendance(df):
 if not isinstance(df,pd.DataFrame): raise TypeError("Input must be a pandas DataFrame")
 if df.empty: raise ValueError("Attendance data is empty")
 missing=REQUIRED-set(df.columns)
 if missing: raise ValueError(f"Missing required columns: {sorted(missing)}")
 if df.student_id.isna().any() or (df.student_id<=0).any(): raise ValueError("student_id must be positive and non-null")
 if pd.to_datetime(df.attendance_date,errors="coerce").isna().any(): raise ValueError("attendance_date contains missing or invalid values")
 if df.status.isna().any() or not set(df.status.unique()).issubset(STATUSES): raise ValueError(f"status must be non-null and one of {sorted(STATUSES)}")
 if df.class_section.isna().any(): raise ValueError("class_section cannot be null")
 late=pd.to_numeric(df.minutes_late,errors="coerce")
 if late.isna().any() or not np.isfinite(late).all() or (late<0).any(): raise ValueError("minutes_late must be finite, numeric and nonnegative")
 if ((df.status!="Late")&(late!=0)).any(): raise ValueError("minutes_late must be zero unless status is Late")
def analyse_attendance(df):
 validate_attendance(df)
 counts=df.status.value_counts().reindex(["Present","Late","Absent"],fill_value=0)
 ss=df.groupby("student_id",as_index=False).agg(total_sessions=("status","size"),present=("status",lambda x:x.isin(["Present","Late"]).sum()),late_count=("status",lambda x:(x=="Late").sum()),absent=("status",lambda x:(x=="Absent").sum()))
 ss["attendance_rate_pct"]=(ss.present/ss.total_sessions*100).round(2)
 daily=df.assign(attendance_date=pd.to_datetime(df.attendance_date)).groupby("attendance_date").agg(records=("student_id","size"),present=("status",lambda x:x.isin(["Present","Late"]).sum())).reset_index()
 daily["attendance_rate_pct"]=(daily.present/daily.records*100).round(2)
 features=ss[["total_sessions","late_count","absent","attendance_rate_pct"]]
 scaled=StandardScaler().fit_transform(features)
 desc=stats.describe(ss.attendance_rate_pct.to_numpy())
 return {"records":len(df),"unique_students":int(df.student_id.nunique()),"status_counts":{k:int(v) for k,v in counts.items()},"overall_attendance_rate_pct":round(float(df.status.isin(["Present","Late"]).mean()*100),2),"student_summary":ss,"daily_summary":daily,"scaled_feature_shape":list(scaled.shape),"scipy_descriptive_statistics":{"nobs":int(desc.nobs),"mean":float(desc.mean),"variance":float(desc.variance) if np.isfinite(desc.variance) else 0.0,"min":float(desc.minmax[0]),"max":float(desc.minmax[1])}}
def run_benchmark(s):
 samples=[]
 for _ in range(s["benchmark_repeats"]):
  t=time.perf_counter(); df=generate_attendance(s["n_records"],s["random_seed"],s["start_date"],s["end_date"],s["attendance_probability"]); mid=time.perf_counter()
  analyse_attendance(df); end=time.perf_counter(); samples.append((mid-t,end-mid,end-t))
 return {"records":s["n_records"],"repeats":len(samples),"median_generation_seconds":round(float(np.median([x[0] for x in samples])),6),"median_validation_analysis_seconds":round(float(np.median([x[1] for x in samples])),6),"median_total_seconds":round(float(np.median([x[2] for x in samples])),6),"note":"In-memory only; excludes package installation, disk I/O and browser rendering."}
def run_pipeline(s):
 df=generate_attendance(s["n_records"],s["random_seed"],s["start_date"],s["end_date"],s["attendance_probability"]); a=analyse_attendance(df)
 out=Path(s["output_dir"]); out.mkdir(parents=True,exist_ok=True); Path("reports").mkdir(exist_ok=True)
 df.to_csv(out/"attendance_records.csv",index=False); a["student_summary"].to_csv(out/"student_summary.csv",index=False); a["daily_summary"].to_csv(out/"daily_summary.csv",index=False)
 compact={k:v for k,v in a.items() if k not in {"student_summary","daily_summary"}}
 Path("reports/attendance_report.json").write_text(json.dumps(compact,indent=2))
 return compact
