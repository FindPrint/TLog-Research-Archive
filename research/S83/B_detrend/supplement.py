"""Declared independent pre-HELD auxiliary comparator: complete raw prefix."""
import argparse, pathlib, math, sys, importlib.util, numpy as np
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("s83b_frozen_aux",P/"run.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert m.hashpath(P/"run.py")=="69c19720d455d84bcd937c39b49099140b722772dcaa40b03ecad12b6a3466c4"
def features(groups,mono,only_meso=False):
 out=[]
 for g in groups:
   x=np.array(g["observed"],float);res={"id":g["id"],"family":g["family"],"truth":g["truth"],"h":{}}
   for h,end in zip(m.H,m.ENDS):
     if only_meso and h!="meso":continue
     a=x[:end];fields,status=m.fields_battery(mono,a)
     fs={"s/"+k:v for k,v in m.simple(a).items()}
     for k,f in fields.items():
       val=f["value"];fs["f/"+k]=val if k!="SpectralRegime" else (float(val=="powerlaw_fbm") if isinstance(val,str) else None)
     res["h"][h]={"features":m.clean(fs),"n":len(a),"status":status,"support":[0,end]}
   out.append(res)
 return out
def setup(d,c):
 models={};thresholds={}
 for h in m.H:
  F=[g["h"][h]["features"] for g in d]
  simple=[k for k in sorted(F[0]) if k.startswith("s/")];allcols=sorted(F[0])
  for t in m.H:
   y=[g["truth"][t] for g in d]
   for k,cols in (("simple",simple),("29",allcols)):models[h+"/"+t+"/"+k]=m.fit_model(F,y,cols)
 for k,v in models.items():
  if k.startswith("meso/meso/"):
   scores=sorted(m.predict(v,g["h"]["meso"]["features"]) for g in c)
   r=math.ceil(.9*(len(scores)+1));thresholds[k]={"rank":r,"threshold":scores[r-1],"scores":scores}
 return {"models":models,"thresholds":thresholds}
def test(d,fit):
 pred=[];scores={}
 for g in d:
  p={}
  for k,v in fit["models"].items():
   h=k.split("/")[0];p[k]=m.predict(v,g["h"][h]["features"])
  pred.append({"id":g["id"],"family":g["family"],"truth":g["truth"],"predictions":p})
 for k in fit["models"]:
  t=k.split("/")[1];y=np.array([g["truth"][t] for g in pred]);p=np.array([g["predictions"][k] for g in pred])
  score={"Brier":float(np.mean((p-y)**2))}
  if k in fit["thresholds"]:
   a=p>fit["thresholds"][k]["threshold"];score.update({"TP":int(np.sum(a&(y==1))),"FP":int(np.sum(a&(y==0))),
    "positives":int((y==1).sum()),"negatives":int((y==0).sum()),"TPR":float(np.mean(a[y==1])),"FPR":float(np.mean(a[y==0]))})
  scores[k]=score
 return pred,scores
def main():
 p=argparse.ArgumentParser();p.add_argument("mode",choices=["dev","held"]);p.add_argument("--mono",required=True);p.add_argument("--out",required=True);p.add_argument("--permit")
 a=p.parse_args();out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=False);mono=m.load_mono(a.mono)
 if a.mode=="dev":
  d=features(m.read(P/"dev/dev_groups.json.gz"),mono);c=features(m.read(P/"dev/cal_neg_groups.json.gz"),mono,True);f=setup(d,c)
  m.save(out/"dev_features.json.gz",d,True);m.save(out/"cal_features.json.gz",c,True);m.save(out/"fit.json",f)
  print("auxiliary DEV",len(d),len(c),len(f["models"]),flush=True)
 else:
  if a.permit!="REMOTE_SUPPLEMENT_FROZEN_GO":raise SystemExit("supplement permit required")
  d=features(m.read(P/"held/held_groups.json.gz"),mono);f=m.read(P/"supplement_dev/fit.json");p,s=test(d,f)
  m.save(out/"held_features.json.gz",d,True);m.save(out/"predictions.json.gz",p,True);m.save(out/"scores.json",s)
  print("auxiliary HELD",len(d),len(f["models"]),flush=True)
if __name__=="__main__":main()
