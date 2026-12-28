"""Independent arithmetic audit of saved S82-B outputs (no training/prediction imports)."""
import collections,gzip,json, math,pathlib,hashlib
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def load(p):
    p=P/p
    with (gzip.open(p,"rt") if p.suffix==".gz" else open(p)) as h:return json.load(h)
count=0;err=0.
def close(a,b,rtol=2e-12,atol=2e-12):
    global count,err
    count+=1
    if a is None or b is None:
       assert a is None and b is None,(a,b)
    else:
       e=abs(float(a)-float(b));err=max(err,e)
       assert math.isclose(float(a),float(b),rel_tol=rtol,abs_tol=atol),(a,b)
def ck(b,msg=""):
    global count
    count+=1;assert b,msg
def finite(v):return isinstance(v,(float,int)) and math.isfinite(v)
def slope(x,y):
    n=len(x);xm=math.fsum(x)/n;ym=math.fsum(y)/n
    return math.fsum((a-xm)*(b-ym) for a,b in zip(x,y))/math.fsum((a-xm)**2 for a in x)
def p_rank(score,c):
    if score is None:return None
    c=[v for v in c if finite(v)]
    return (1+sum(v>=score for v in c))/(1+len(c))
def null_max(values,st):
    q=[abs((values[k]-med)/scale) for k,(med,scale) in st.items() if finite(values[k])]
    return max(q) if q else None
H=("micro","meso","macro")
D=("native_TwoNN","native_LevinaBickel","f3_TwoNN","f3_LevinaBickel")
M=("canonical3","canonical4","canonical5","nonlinear4","disconnected")
dev=load("dev/dev_groups.json.gz");held=load("held/held_groups.json.gz");fit=load("dev/fit.json");p=load("held/predictions.json.gz");summary=load("held/summary.json")
ck(len(dev)==len(held)==len(p)==90);ck(len(fit["models"])==len(p[0]["pred"]))
ck(set(g["D"] for g in dev)=={2,4,6});ck(set(g["D"] for g in held)=={3,5})
ck(set(g["geometry"] for g in dev)=={"curved","sphere"});ck(set(g["geometry"] for g in held)=={"curved","sphere","torus"})
ck(len(set(g["trace_sha256"] for g in dev+held))==180);ck(len(set(g["cloud_sha256"] for g in dev+held))==180)
for g in dev+held:
    c=g["coupling"];l=[math.log(b) for b in c["b"]];v=c["logu_observed"];t=c["logu_truth"]
    close(-slope(l,v),c["target"]["global"])
    for i,h in enumerate(H):close(-slope(l[2*i:2*i+3],v[2*i:2*i+3]),c["target"][h])
    if g["coupling_family"].startswith("canonical"):
        close(-slope(l,t),g["D"]-c["canonical_ref"])
    elif g["coupling_family"]=="nonlinear4":
        a=.6;lam=4-g["D"];u0=c["u0_truth"]
        for x,v in zip(l,t):
            # integrated inverse u, equivalent but differently expressed
            h=-math.expm1(-lam*x)/lam if lam else x
            close(-math.log(math.exp(-lam*x)/u0+a*h),v)
    for h in H:
        ck(len(g["h"][h]["fields"])==29)
        ck(set(g["h"][h]["direct"])==set(D))
        for k,f in g["h"][h]["fields"].items():
            ck(f["typed_contract"]["physical_dimension_certified"]==False)
            if f["value"] is None:ck(f["status"] in ["NON_ESTIMABLE","REFUSED_PREFLIGHT"])
for m in M:
    q=[g for g in dev if g["coupling_family"]==m]
    close(fit["references"][m]["free"],math.fsum(g["D"]-g["coupling"]["target"]["global"] for g in q)/len(q))
    close(fit["references"][m]["family_mean"],math.fsum(g["coupling"]["target"]["global"] for g in q)/len(q))
for h in H:
    ff=fit["directfit"]["models"][h]
    for k,f in ff.items():
        q=[g for g in dev if finite(g["h"][h]["direct"][k]["value"])]
        x=[g["h"][h]["direct"][k]["value"] for g in q];y=[g["D"] for g in q]
        s=slope(x,y);ic=math.fsum(y)/len(y)-s*math.fsum(x)/len(x)
        close(s,f["slope"]);close(ic,f["intercept"])
        close(math.fsum(abs(ic+s*a-b) for a,b in zip(x,y))/len(x),f["dev_mae"])
    ck(fit["directfit"]["selected"][h]==min(ff,key=lambda k:(ff[k]["dev_mae"],k)))
for g,z in zip(held,p):
    ck(g["id"]==z["id"])
    for h in H:
        dat=g["h"][h];ff=fit["directfit"]["models"][h];raw={k:v["value"] for k,v in dat["direct"].items()}
        cal={k:ff[k]["intercept"]+ff[k]["slope"]*v if finite(v) and k in ff else None for k,v in raw.items()}
        for k in D:close(cal[k],z["h"][h]["calibrated"][k]);close(raw[k],z["h"][h]["raw"][k])
        val=cal[fit["directfit"]["selected"][h]];close(val,z["h"][h]["d_selected"])
        for r in (2,3,4,5,8):
           close(val-r if finite(val) else None,z["h"][h]["fixed_predictions"][str(r)])
        fre=fit["references"][g["coupling_family"]]["free"];close(val-fre if finite(val) else None,z["h"][h]["fixed_predictions"]["free"])
        fields={k:v["value"] for k,v in dat["fields"].items()}
        ns=fit["nullfit"][h];sc=null_max(fields,ns["stats"]);rk=p_rank(sc,ns["cal_scores"])
        close(sc,z["h"][h]["C7_score"]);close(rk,z["h"][h]["C7_rank"])
        f={}
        for k,v in fields.items():
           f["v/"+k]=v if k!="SpectralRegime" else float(v=="powerlaw_fbm") if isinstance(v,str) else None
        f.update({"simple/"+k:v for k,v in dat["simple"].items()})
        f.update({"mech/"+k:int(k==g["coupling_family"]) for k in M})
        f.update({"direct":val,"null_score":sc,"null_rank":rk,"available_fraction":sum(v is not None for v in fields.values())/29,
         "direct_fraction":sum(finite(v) for v in raw.values())/4,"support_ratio":dat["n_temporal"]/dat["n_geometry"]})
        for k,mod in fit["models"].items():
          if not k.startswith(h+"/"):continue
          pieces=[1.]
          for s in mod["stats"]:
            v=f[s["feature"]];good=finite(v)
            if s["scale"] is not None:pieces.append(min(20.,max(-20.,(v-s["median"])/s["scale"])) if good else 0.)
            if s["mask"]:pieces.append(float(not good))
          ck(len(pieces)==len(mod["beta"]))
          close(math.fsum(a*b for a,b in zip(pieces,mod["beta"])),z["pred"][k])
for k,table in summary["model_scores"].items():
    t=k.split("/")[1]
    selected=[g for g in p]
    close(math.fsum(abs(g["pred"][k]-g["target"][t]) for g in selected)/len(selected),table["all"]["MAE"])
nd=load("dev/null_dev.json.gz");nc=load("dev/null_cal.json.gz");nh=load("held/null_held.json.gz");npred=load("held/null_decisions.json.gz")
ck(len(nd)==32 and len(nc)==len(nh)==64)
for h in H:
    fs=fit["nullfit"][h]
    for i,g in enumerate(nc):close(null_max(g["h"][h],fs["stats"]),fs["cal_scores"][i])
for i,g in enumerate(nh):
    a=max(null_max(g["h"][h],fit["nullfit"][h]["stats"]) for h in H)
    close(a,npred[i]["global_score"]);close(p_rank(a,fit["nullfit"]["global_cal_scores"]),npred[i]["global_p"])
k=sum(g["global_p"]<=.05 for g in npred);ck(k==summary["gate7_null"]["false_alerts"])
n=len(npred);q=k/n;z=1.959963984540054;up=(q+z*z/(2*n)+z*math.sqrt(q*(1-q)/n+z*z/(4*n*n)))/(1+z*z/n)
close(up,summary["gate7_null"]["wilson95_upper"])
# primary gate gain recalculation from recorded group predictions without importing run functions
data=[]
for g in p:
    target=g["target"]["global"];h=g["h"]["meso"]["fixed_predictions"];m=g["h"]["macro"];pred=g["pred"];c=g["coupling_family"]
    y0=abs(m["raw_selected"]-g["D"])-abs(m["d_selected"]-g["D"])
    y1=abs(h["family_mean"]-target)-abs(h["free"]-target) if c.startswith("canonical") else None
    q=str(summary["alternative_4_selected_dev"]);y2=abs(h[q]-target)-abs(h["4"]-target) if c=="canonical4" else None
    y3=abs(h["4"]-target)-abs(h["free"]-target) if c.startswith("canonical") else None
    a="meso/global/";y4=abs(pred[a+"geo"]-target)-abs(pred[a+"geo+29"]-target)
    y5=abs(pred[a+"H4/all"]-target)-abs(pred[a+"H8/all"]-target)
    data.append([y0,y1,y2,y3,y4,y5])
for i,g in enumerate(summary["gates"]):
    vals=[v[i] for v in data if v[i] is not None]
    close(math.fsum(vals)/len(vals),g["gain"]);ck(len(vals)==g["n"])
    # exact same seed definition, alternate implementation of test by weighted rows
    r=np.random.Generator(np.random.PCG64(np.random.SeedSequence([828200,i+1,0])))
    a=np.asarray(vals);j=r.integers(len(a),size=(5000,len(a)));b=a[j].sum(axis=1)/len(a)
    for x,y in zip(np.quantile(b,[.025,.975]),g["ci95"]):close(x,y)
    s=r.choice(np.array([-1.,1.]),size=(9999,len(a)))
    pp=(1+np.count_nonzero((s@a)/len(a)>=a.mean()))/10000
    close(pp,g["p"])
order=sorted(range(6),key=lambda i:summary["gates"][i]["p"]);r=0.
for i,j in enumerate(order):
  r=max(r,min(1.,summary["gates"][j]["p"]*(6-i)));close(r,summary["gates"][j]["holm_p"])
print(json.dumps({"status":"PASS","assertions":count,"max_abs_difference":err,"groups":len(dev)+len(held),"predictions":len(p)*len(fit["models"])},indent=2))
