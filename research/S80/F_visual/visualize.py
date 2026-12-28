#!/usr/bin/env python3
"""Read-only descriptive exporter. Input JSON explicit schema; no classifier."""
import argparse, hashlib, json, math, os
from pathlib import Path
import numpy as np
os.environ.setdefault("MPLCONFIGDIR", "/tmp/tlog-s80-f-mpl")
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams.update({"svg.hashsalt":"TLog-S80-F", "font.size":10, "axes.spines.top":False,"axes.spines.right":False})
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

def numeric(v, allow_missing=False):
    def check(z):
        if isinstance(z,list): return [check(a) for a in z]
        if z is None and allow_missing:return np.nan
        if type(z) not in (float,int) or not math.isfinite(z):raise ValueError("finite numeric input (or explicit null where allowed)")
        if isinstance(z,int) and int(float(z))!=z:raise ValueError("integer loses precision in binary64")
        return z
    a=np.asarray(check(v),dtype=float)
    return a

def metadata(d):
    for k in ("source","units"):
        if not isinstance(d.get(k),str) or not d[k].strip(): raise ValueError(f"{k} required")
    if d.get("interpretation")!="DESCRIPTIVE_ONLY":raise ValueError("DESCRIPTIVE_ONLY required")
    if d.get("order") not in ("ordered","unordered","scale","fields"):raise ValueError("explicit order required")

def caption(fig,d):
    fig.suptitle(f"{d['source']}  |  DESCRIPTIVE ONLY",fontsize=14,fontweight="bold")
    

def ordered(d):
    t=numeric(d["t"]);x=numeric(d["values"],True)
    if t.ndim!=1 or x.shape!=t.shape or len(x)<2 or not np.all(np.diff(t)>0):raise ValueError("strictly increasing explicit coordinates required")
    if not isinstance(d.get("time_unit"),str) or not d["time_unit"]: raise ValueError("time_unit required")
    ws=d["windows"]
    if not isinstance(ws,list) or not ws or any(type(w)!=int or w<8 or w>len(x) for w in ws):raise ValueError("window >=8 and <= N")
    if len(set(ws))!=len(ws):raise ValueError("unique windows")
    step=d["step"]
    if type(step)!=int or step<1:raise ValueError("positive integer step")
    fig,axes=plt.subplots(3,1,figsize=(11,9),layout="constrained")
    axes[0].plot(t,x,lw=1,color="#264653")
    axes[0].set(ylabel=d["units"],xlabel=d["time_unit"],title="Raw trajectory • gaps not compacted")
    finite=np.isfinite(x)
    adj=finite[:-1]&finite[1:]
    axes[1].scatter(x[:-1][adj],x[1:][adj],s=7,alpha=.5,color="#457b9d")
    axes[1].set(xlabel=f"x(t) [{d['units']}]",ylabel=f"x(next) [{d['units']}]",title="Adjacent observed pairs (not a fixed delay if cadence varies)")
    exported=[]
    for w in ws:
        ends=np.arange(w-1,len(x),step)
        vals=[]
        for end in ends:
            seg=x[end-w+1:end+1]; tt=t[end-w+1:end+1]
            complete=np.all(np.isfinite(seg))
            dt=np.diff(tt)
            regular=bool(np.allclose(dt,dt[0],rtol=1e-9,atol=0))
            val=None
            if complete and regular:
                z=seg-seg.mean()
                ps=np.abs(np.fft.rfft(z*np.hanning(w)))**2
                ps[0]=0
                if np.all(np.isfinite(ps)) and ps.sum()>0:
                    # frequency in physical coordinate units, for this window only.
                    val=float(np.fft.rfftfreq(w,float(dt[0]))[np.argmax(ps)])
            vals.append(np.nan if val is None else val)
            exported.append({"end":float(t[end]),"start":float(tt[0]),"n":w,"duration":float(tt[-1]-tt[0]),"status":"DESCRIPTIVE" if val is not None else ("MISSING" if not complete else "IRREGULAR_OR_UNRESOLVED"),"peak":val})
        axes[2].plot(t[ends],vals,marker=".",label=f"w={w}")
        bad=np.isnan(vals);axes[2].plot(t[ends][bad],np.zeros(sum(bad)),linestyle="none",marker="x",color="#777777",clip_on=False)
    axes[2].set(title="Windowed spectral peak • x = unavailable (not zero)",xlabel=f"window end [{d['time_unit']}]",ylabel=f"cycles / {d['time_unit']}")
    axes[2].legend()
    caption(fig,d);return fig,{"windows":exported,"n_raw":len(x),"n_finite":int(finite.sum()),"adjacent_pairs":int(adj.sum())}

def unordered(d):
    x=numeric(d["values"])
    if x.ndim!=2 or x.shape[0]<3 or x.shape[1]!=2:raise ValueError("explicit 2D cloud required; no projection guessed")
    cap=d.get("max_points",420)
    if type(cap)!=int or not 3<=cap<=2048:raise ValueError("3<=max_points<=2048")
    # Canonical lexicographic order only for graphic selection; no time claims.
    x=x.copy();x[x==0]=0;x=x[np.lexsort((x[:,1],x[:,0]))]
    seed=d.get("seed",0)
    if type(seed)!=int or seed<0:raise ValueError("nonnegative integer seed")
    n=len(x);idx=np.arange(n) if n<=cap else np.sort(np.random.Generator(np.random.PCG64(seed)).choice(n,cap,replace=False))
    z=x[idx]
    with np.errstate(over="raise",invalid="raise"):
        dist=np.hypot(z[:,None,0]-z[None,:,0],z[:,None,1]-z[None,:,1])
    np.fill_diagonal(dist,np.inf)
    nearest=np.argmin(dist,axis=1);r=dist[np.arange(len(z)),nearest]
    fig,axes=plt.subplots(1,2,figsize=(11,5.2),layout="constrained")
    ax=axes[0];ax.scatter(x[:,0],x[:,1],s=5,color="#b6c2ca",label="available rows")
    ax.scatter(z[:,0],z[:,1],s=9,color="#264653",label="retained rows")
    for a,b in zip(z,z[nearest]):ax.plot([a[0],b[0]],[a[1],b[1]],lw=.35,color="#d97706",alpha=.6)
    ax.set(title=f"Nearest-neighbor edges • n={n}, retained={len(z)}",xlabel=f"x [{d['units']}]",ylabel=f"y [{d['units']}]");ax.set_aspect("equal");ax.legend()
    axes[1].hist(r,bins=20,color="#457b9d",edgecolor="white");axes[1].set(title="Nearest distances, retained cloud only",xlabel=f"Euclidean distance [{d['units']}]",ylabel="count")
    caption(fig,d);return fig,{"nominal_n":n,"retained_n":len(z),"duplicate_retained":len(z)-len(np.unique(z,axis=0)),"zero_distances":int((r==0).sum()),"seed":seed,"retained_hash":hashlib.sha256(z.astype("<f8").tobytes()).hexdigest(),"method":"lexsort_then_PCG64_rank_sample; visualization only; ties choose first canonical rank","n_eff":None}

def scale(d):
    L=numeric(d["L"]);q=numeric(d["local"],True);r=numeric(d["reference"],True)
    if L.ndim!=1 or len(L)<2 or q.shape!=L.shape or r.shape!=L.shape or np.any(L<=0) or not np.all(np.diff(L)>0):raise ValueError("positive increasing L and aligned local/reference")
    if d["units"]!="dimensionless" or d.get("quantity")!="d_log_Q_d_log_L":raise ValueError("scale integral needs explicit dimensionless logarithmic slopes")
    t=np.log(L)-np.log(L[0])
    if not np.all(np.diff(t)>0):raise ValueError("log-scale coordinates unresolved")
    with np.errstate(over="raise",invalid="ignore"):
        delta=q-r
        cum=np.r_[0,np.cumsum((delta[:-1]+delta[1:])*np.diff(t)/2)]
    if np.isinf(delta).any() or np.isinf(cum).any():raise ValueError("unrepresentable scale contrast")
    fig,axes=plt.subplots(2,1,figsize=(9,7),layout="constrained")
    axes[0].plot(L,q,"o-",label="local logarithmic slope Q");axes[0].plot(L,r,"s--",label="reference logarithmic slope R")
    axes[0].plot(L,delta,"^:",label="signed difference");axes[0].axhline(0,color="#777",lw=.6);axes[0].legend()
    axes[0].set(title="Local scale profile",ylabel="dimensionless slope")
    axes[1].plot(L,cum,"o-",label="trapezoidal integral of slope difference")
    if "log_Q_over_R" in d:
        obs=numeric(d["log_Q_over_R"],True)
        if obs.shape!=L.shape:raise ValueError("aligned observed log ratio required")
        axes[1].plot(L,obs-obs[0],"s--",label="measured log-ratio difference")
    for ax in axes:ax.set_xscale("log");ax.set_xlabel("L / declared unit")
    axes[1].axhline(0,color="#777",lw=.6);axes[1].set(title="Cumulative tension • missing intervals invalidate subsequent integral",ylabel="dimensionless");axes[1].legend()
    caption(fig,d);return fig,{"L":L.tolist(),"delta":[float(v) if np.isfinite(v) else None for v in delta],"integral":[float(v) if np.isfinite(v) else None for v in cum],"method":"trapezoidal in log L; not a physics test"}

def fields(d):
    if d.get("units")!="dimensionless" or d.get("quantity")!="signed_standardized_descriptive":raise ValueError("only explicit signed standardized contrasts; no unscaled field mixing")
    a=numeric(d["values"],True); cols=d["columns"];rows=d["rows"];status=np.array(d["status"],dtype=str)
    if a.ndim!=2 or a.shape!=(len(rows),len(cols)) or status.shape!=a.shape:raise ValueError("aligned matrix, labels and qualification required")
    allowed=status=="AVAILABLE"
    if np.any(allowed & ~np.isfinite(a)):raise ValueError("available cell must be finite")
    a=np.where(allowed,a,np.nan)
    lim=max(1,float(np.max(np.abs(a[np.isfinite(a)]))) if np.isfinite(a).any() else 1)
    fig,ax=plt.subplots(figsize=(max(8,len(rows)*.9),max(4,len(cols)*.28+1.5)),layout="constrained")
    palette=matplotlib.colormaps["RdBu_r"].copy();palette.set_bad("#b6b6b6")
    im=ax.imshow(a.T,aspect="auto",cmap=palette,norm=TwoSlopeNorm(vmin=-lim,vcenter=0,vmax=lim))
    ax.set_yticks(range(len(cols)),[k+" (coded category)" if k=="SpectralRegime" else k for k in cols]);ax.set_xticks(range(len(rows)),rows,rotation=0)
    fig.colorbar(im,ax=ax,label="signed standardized contrast")
    ax.set_title("Gray = unavailable / withheld; direction is contrast sign, never physical class")
    caption(fig,d);return fig,{"available_cells":int(np.isfinite(a).sum()),"total_cells":int(a.size),"status_counts":{k:int((status==k).sum()) for k in sorted(set(status.ravel()))}}

def render(d):
    metadata(d)
    if any(k in d for k in ("labels","future","target","truth")):raise ValueError("no target or truth in generic exporter")
    return {"ordered":ordered,"unordered":unordered,"scale":scale,"fields":fields}[d["order"]](d)

def savefig(fig,out):
    fig.savefig(out.with_suffix(".png"),dpi=145,metadata={"Software":"TLog S80-F"})
    fig.savefig(out.with_suffix(".svg"),metadata={"Date":None,"Creator":"TLog S80-F"})
    plt.close(fig)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    if a.output.suffix:raise ValueError("output stem must have no suffix")
    targets=[a.output.with_suffix(s) for s in (".png",".svg",".json")]
    if any(a.input.resolve()==t.resolve() or t.exists() or t.is_symlink() for t in targets):raise ValueError("output collision; never overwrite input or prior evidence")
    raw=a.input.read_bytes();d=json.loads(raw);fig,meta=render(d)
    a.output.parent.mkdir(parents=True,exist_ok=True);savefig(fig,a.output)
    meta.update(source=d["source"],input_sha256=hashlib.sha256(raw).hexdigest(),interpretation="DESCRIPTIVE_ONLY")
    targets[-1].write_text(json.dumps(meta,sort_keys=True,allow_nan=False,indent=2)+"\n")
if __name__=="__main__":main()
