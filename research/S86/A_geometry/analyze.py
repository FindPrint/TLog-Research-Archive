import pathlib, json,gzip,collections
import numpy as np
from matplotlib import pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parent
def read(n):
 p=ROOT/n;return json.loads(gzip.decompress(p.read_bytes()) if p.suffix==".gz" else p.read_bytes())
def vals(a):return np.array([np.nan if v is None else v for v in a],float)
def metrics(p,y):
 ok=np.isfinite(p);near=(y>=3.5)&(y<=4.5)&ok
 cls=lambda a:np.where(a<3.875,-1,np.where(a>4.125,1,0))
 err=abs(p[ok]-y[ok])
 return {"coverage":float(ok.mean()),"mae":float(err.mean()) if ok.any() else None,"bias":float(np.mean(p[ok]-y[ok])) if ok.any() else None,"error_q05_q95":np.quantile(err,[.05,.95]).tolist() if ok.any() else None,"near4_accuracy":float(np.mean(cls(p[near])==cls(y[near]))) if near.any() else None,"near4_coverage":float(near.sum()/np.sum((y>=3.5)&(y<=4.5)))}
def paired(a,b,y):
 ok=np.isfinite(a)&np.isfinite(b);delta=abs(a[ok]-y[ok])-abs(b[ok]-y[ok]);r=np.random.default_rng(860086)
 if not ok.any():return {"n":0,"gain":None,"delta":None,"ci95":None}
 rr=r.integers(0,len(delta),(2000,len(delta)));d=delta.mean();den=np.mean(abs(a[ok]-y[ok]))
 return {"n":int(ok.sum()),"gain":float(d/den) if den>0 else None,"delta":float(d),"ci95":np.quantile(delta[rr].mean(1),[.025,.975]).tolist()}
def analyze():
 gs=read("held.json.gz");pr=read("pred.json.gz");y=np.array([g["D"] for g in gs]);gates=[];summary={};descriptive={}
 def gate(name,condition):gates.append({"name":name,"pass":bool(condition)})
 for v,pp in pr.items():
  summary[v]={k:metrics(vals(p),y) for k,p in pp.items()}
  summ=summary[v]
  summ["paired"]={}
  for name in ("F3_TwoNN","F3_LB","native_TwoNN","native_LB","F3_D1_slope","F3_D2_slope"):
   if "cal/"+name in pp:summ["paired"][name]=paired(vals(pp["raw/"+name]),vals(pp["cal/"+name]),y)
  for name in ("simple+geometry","simple+projection29","all"):summ["paired"][name]=paired(vals(pp["simple"]),vals(pp[name]),y)
  inv={k:sum(bool(g["views"][v]["invariance"][k]) for g in gs) for k in gs[0]["views"][v]["invariance"]}
  rank=[g["views"][v]["simple"]["rank"] for g in gs]
  desc={"invariance":inv,"rank_by_D":{},"projection":{}}
  for d in sorted(set(y)):
   z=[rank[i] for i in range(len(gs)) if y[i]==d];desc["rank_by_D"][str(d)]=[int(min(z)),int(max(z))]
  for k in gs[0]["views"][v]["projection"]:
   f=[g["views"][v]["projection"][k] for g in gs];ver=[e["value"] for e in f];nu=[x for x in ver if isinstance(x,(int,float))]
   desc["projection"][k]={"status_counts":dict(collections.Counter(e["status"] for e in f)),"range":[float(min(nu)),float(max(nu))] if nu else None,"q25_q75":np.quantile(nu,[.25,.75]).tolist() if nu else None,"category":dict(collections.Counter(x for x in ver if isinstance(x,str))),"typed":f[0]["typed"]}
  descriptive[v]=desc
  if v.endswith("macro"):
   for name,invk in [("F3_TwoNN","same_TwoNN"),("F3_LB","same_LB")]:
    m=summ["raw/"+name];p=summ["paired"].get(name,{})
    # Near4 accuracy is raw. Calibration is tested independently on MAE.
    gate(v+"/"+name+"/coverage",m["coverage"]>=.95)
    gate(v+"/"+name+"/raw_mae",m["mae"] is not None and m["mae"]<=.5)
    gate(v+"/"+name+"/cal_gain",p.get("gain") is not None and p["gain"]>=.1 and p["ci95"][0]>0)
    gate(v+"/"+name+"/near4",m["near4_accuracy"] is not None and m["near4_accuracy"]>=.8)
    gate(v+"/"+name+"/invariance",inv["same_selected_hash"]==len(gs) and inv[invk]==len(gs))
   for name in ("simple+geometry","simple+projection29"):
    p=summ["paired"][name];gate(v+"/"+name,p["gain"] is not None and p["gain"]>=.1 and p["ci95"][0]>0)
 s={"gates":gates,"passed":sum(g["pass"] for g in gates),"total":len(gates),"metrics":summary,"descriptive":descriptive}
 (ROOT/"summary.json").write_text(json.dumps(s,sort_keys=True,indent=2)+"\n")
 # Figure 1 all D and both ambient at 3 supports, no fictitious higher-dimensional embedding.
 fig,axs=plt.subplots(2,3,figsize=(16,9),sharex=True,sharey=True)
 for ax,(v,pp) in zip(axs.flat,pr.items()):
  for k,color in [("raw/F3_TwoNN","tab:blue"),("raw/F3_LB","tab:orange"),("raw/native_TwoNN","tab:green"),("raw/native_LB","tab:red")]:
   d=np.unique(y);a=vals(pp[k]);q=np.array([np.nanquantile(a[y==t],[.25,.5,.75]) for t in d]);ax.plot(d,q[:,1],"-o",ms=3,label=k[4:],color=color);ax.fill_between(d,q[:,0],q[:,2],color=color,alpha=.12)
  ax.plot([1,10],[1,10],"k--",lw=1);ax.axvline(4,color="grey",ls=":");ax.axhline(4,color="grey",ls=":");ax.set_title(v);ax.set_xticks(range(1,11));ax.grid(alpha=.2)
 axs[0,0].legend(fontsize=8);fig.supxlabel("D intrinsèque du support générateur");fig.supylabel("Dimension géométrique descriptive");fig.tight_layout();fig.savefig(ROOT/"atlas_1_10D.png",dpi=135);plt.close(fig)
 fig,axs=plt.subplots(1,2,figsize=(11,5),sharey=True)
 for ax,v in zip(axs,["low/macro","high/macro"]):
  pp=pr[v];near=(y>=3.5)&(y<=4.5)
  for name,mk in [("raw/F3_TwoNN","o"),("cal/F3_TwoNN","x"),("raw/F3_LB","s"),("cal/F3_LB","+")]:
   if name in pp:ax.scatter(y[near],vals(pp[name])[near]-y[near],s=20,alpha=.6,label=name,marker=mk)
  ax.axhline(0,color="black");ax.axvline(4,color="grey",ls=":");ax.set_xticks([3.5,3.75,4,4.25,4.5]);ax.set_title(v);ax.grid(alpha=.2);ax.legend(fontsize=7)
 fig.supxlabel("D générateur autour de 4");fig.supylabel("Erreur descriptive (estimée - vraie)");fig.tight_layout();fig.savefig(ROOT/"reference_4.png",dpi=135);plt.close(fig)
 fig,axs=plt.subplots(1,2,figsize=(12,5),sharey=True)
 for ax,v in zip(axs,["low/macro","high/macro"]):
  for name,color in [("ambient","grey"),("rank","red"),("participation","blue"),("pca95","green")]:
   a=np.array([g["views"][v]["simple"][name] for g in gs]);ax.scatter(y,a,s=15,alpha=.45,label=name,color=color)
  ax.plot([1,10],[1,10],"k--",lw=1);ax.set_title(v);ax.legend();ax.set_xticks(range(1,11));ax.grid(alpha=.2)
 fig.supxlabel("D intrinsèque");fig.supylabel("Ambient et témoins linéaires (pas équivalents à D)");fig.tight_layout();fig.savefig(ROOT/"ambient_rank.png",dpi=135);plt.close(fig)
 print(s["passed"],s["total"])
if __name__=="__main__":analyze()
