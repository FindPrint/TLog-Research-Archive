"""Exploratory vector digitization; no raw measurements or certified intervals."""
import argparse,csv,itertools,json,math,hashlib,tarfile,io
from pathlib import Path
import numpy as np
import fitz
p=argparse.ArgumentParser();p.add_argument('--source',default='source.tar');p.add_argument('--out',default='RESULTS.json');p.add_argument('--csv',default='FIGURE_DIGITIZED.csv');args=p.parse_args()
source=Path(args.source).read_bytes()
with tarfile.open(fileobj=io.BytesIO(source),mode='r:*') as tar:
    names=tar.getnames()
    fig=tar.extractfile('yh_Plot.pdf').read()
d=fitz.open(stream=fig,filetype='pdf')[0].get_drawings()
panels={
'a1': dict(xids=[3,5,7,9],xt=np.log([2,3,4,5]),yids=[0,1,2],yt=np.log([2,3,4]),series={'S2':(15,45,45,55),'Tw':(59,89,89,99)}),
'a2': dict(xids=[103,105,107,109],xt=[2,3,4,5],yids=[111,112,113],yt=[6,9,12],series={'S2':(115,134,134,143),'Tw':(143,161,161,170)})
}
rows=[]; cal={}
for panel,c in panels.items():
    x=np.array([d[i]['rect'].x0 for i in c['xids']]);y=np.array([d[i]['rect'].y0 for i in c['yids']])
    ax,bx=np.polyfit(x,c['xt'],1);ay,by=np.polyfit(y,c['yt'],1)
    cal[panel]={'x_fit':[ax,bx],'y_fit':[ay,by],'x_max_tick_residual':max(abs(ax*x+bx-c['xt'])),'y_max_tick_residual':max(abs(ay*y+by-c['yt']))}
    conv=(lambda y: math.exp(ay*y+by)) if panel=='a1' else (lambda y: math.sqrt(ay*y+by))
    for s,(start,stop,mstart,mend) in c['series'].items():
        for i in range(mstart,mend):
            r=d[i]['rect'];px=(r.x0+r.x1)/2;py=(r.y0+r.y1)/2
            L_f=.55*math.exp(math.exp(ax*px+bx)) if panel=='a1' else math.exp(ax*px+bx)
            L=round(L_f); assert abs(L-L_f)<.1
            bars=[d[j]['rect'] for j in range(start,stop) if abs((d[j]['rect'].x0+d[j]['rect'].x1)/2-px)<.1]
            assert bars
            pos=[py]+[z.y0 for z in bars]+[z.y1 for z in bars]
            lo=min(conv(t) for t in [min(pos)-.1,max(pos)+.1]);hi=max(conv(t) for t in [min(pos)-.1,max(pos)+.1])
            rows.append(dict(panel=panel,series=s,L=L,L_inferred=L_f,x_pt=px,y_pt=py,Y=conv(py),bar_span_pt=max(pos)-min(pos),Y_graph_lo=lo,Y_graph_hi=hi))
with open(args.csv,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
by={(r['panel'],r['series'],r['L']):r for r in rows}
def opt(t,r):return math.log1p(t*(r-1))-t*math.log(r)
def prediction(a,b,t,model):
    if model=='marginal':return .5*math.log((1-t)*math.exp(2*a)+t*math.exp(2*b))
    if model=='power':return (1-t)*a+t*b
    raise ValueError(model)
def status(a,m,b,t):
    valid=[]
    for mode in ('power','marginal'):
        low=prediction(a[0],b[0],t,mode);high=prediction(a[1],b[1],t,mode)
        if max(low,m[0])<=min(high,m[1]):valid.append(mode)
    return 'AMBIGUOUS' if len(valid)==2 else 'NEITHER' if not valid else valid[0].upper()+'_ONLY'
from collections import Counter
out={'source_sha256':hashlib.sha256(source).hexdigest(),'figure_sha256':hashlib.sha256(fig).hexdigest(),'source_contents':names,'calibration':cal,'series':{},'design':[],'data_status':'FIGURE_DIGITIZATION_ONLY_NOT_RAW_OR_CERTIFIED_INTERVALS'}
for s in ('S2','Tw'):
    sizes=sorted(r['L'] for r in rows if r['series']==s and r['panel']=='a2')
    assert sizes==[6,8,12,16,24,32,48,64,96],sizes
    A=[by['a1',s,L] for L in sizes]; B=[by['a2',s,L] for L in sizes]
    env=[(math.log(min(a['Y_graph_lo'],b['Y_graph_lo'])),math.log(max(a['Y_graph_hi'],b['Y_graph_hi']))) for a,b in zip(A,B)]
    y=[math.log(b['Y']) for b in B]; pred=[]
    for i,L in enumerate(sizes[1:-1],1):
        t=math.log(L/sizes[0])/math.log(sizes[-1]/sizes[0])
        pred.append({'L':L,'observed_log_Y':y[i],'power':prediction(y[0],y[-1],t,'power'),'marginal':prediction(y[0],y[-1],t,'marginal'),'constant':math.log((math.exp(y[0])+math.exp(y[-1]))/2)})
    stress={}
    for eps in (0,.001,.005,.01):
        counts=Counter()
        for i,j,k in itertools.combinations(range(len(sizes)),3):
            t=math.log(sizes[j]/sizes[i])/math.log(sizes[k]/sizes[i]); box=[(env[q][0]-eps,env[q][1]+eps) for q in (i,j,k)]
            counts[status(*box,t)]+=1
        stress[str(eps)]=dict(counts)
    out['series'][s]={'sizes':sizes,'max_abs_cross_panel_relative_Y':max(abs(a['Y']/b['Y']-1) for a,b in zip(A,B)),'collapsed_bar_count_a2':sum(b['bar_span_pt']<.001 for b in B),'smallest_and_largest_Y_a2':[B[0]['Y'],B[-1]['Y']], 'endpoint_predictions':pred,'mae_log_Y':{q:float(np.mean([abs(z[q]-z['observed_log_Y']) for z in pred])) for q in ('power','marginal','constant')},'triplet_status_graphical_stress':stress}
for low,high in ((6,9),(8,32),(8,96),(16,96)):
    r=math.log(high/.55)/math.log(low/.55);t=1/math.log(r)-1/(r-1);Lstar=low*(high/low)**t
    values=[(opt(math.log(L/low)/math.log(high/low),r),L) for L in range(low+1,high)]
    J,L=max(values)
    assert abs(L-Lstar)<1 and J<=opt(t,r)+1e-12
    mid=math.sqrt(low*high)
    out['design'].append(dict(L_low=low,L_high=high,L_opt_cont=Lstar,L_opt_integer=L,J_integer=J,J_midpoint=opt(.5,r),J_opt_cont=opt(t,r),Y_log_error_bound=J/8,site_ratio=(high/low)**4))
Path(args.out).write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
