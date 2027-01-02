"""Independent check of source hashes, MIT parser witness, support, catalogue and aggregates."""
import argparse,hashlib,json,math,struct
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
P=Path(__file__).resolve().parent
def alt_parse(buf):
    p=0;t=0;out=[]
    while p<len(buf):
        if p+2>len(buf):raise AssertionError('truncated')
        lo,hi=buf[p],buf[p+1];p+=2
        a=hi//4;n=lo+(hi%4)*256
        if a==0 and n==0:assert not any(buf[p:]);break
        if a==59:
            h,l=struct.unpack_from('<hH',buf,p);p+=4;t+=h*65536+l
        elif a==63:
            out[-1][2]=buf[p:p+n].decode('latin-1');p+=n+n%2
        elif a in (60,61,62):pass
        else:
            t+=n
            if a:out.append([t,a,''])
    else:raise AssertionError('EOF')
    return out
def run(data,detail,result):
    d=json.loads(Path(detail).read_text());r=json.loads(Path(result).read_text());s=json.loads((P/'source_metadata.json').read_text())
    counter=Counter()
    def ck(ok,k):
        assert ok,k
        counter[k]+=1
    for f in s['files']:
        b=(Path(data)/Path(f['path']).name).read_bytes();ck(hashlib.sha256(b).hexdigest()==f['sha256'],'source_hash')
    by={(x['subject'],x['label']):x for x in d['rows']}
    refuse={(x['subject'],x['label']):x for x in d['refusals']}
    total=0
    for i in range(1,14):
        a=alt_parse((Path(data)/f'x{i:03}.aux').read_bytes());b=alt_parse((Path(data)/f'x{i:03}.atr').read_bytes())
        if i==1:ck([x[0]+1 for x in a[1:]]==[9731,184604,187954,364599,480720],'source_MATLAB_example')
        beat=b[1:];total+=len(beat);t=np.array([x[0] for x in beat]);typ=np.array([x[1] for x in beat]);dt=np.diff(t)/256.
        for label in ('Walking','2-Back'):
            key=i,label;ck((key in by)!=(key in refuse),'event_ledger')
            if key in refuse:continue
            x=by[key];e=[q[0] for q in a if q[2]=='FAROS_Marker/'+label];ck(e==[x['event']],'raw_only_label')
            prev=x['pre_boundary'];nxt=x['post_boundary'];e=e[0]
            ix=np.where((t[:-1]>=max(e-240*256,prev+20*256))&(t[1:]<=e-20*256))[0][-128:]
            jx=np.where((t[:-1]>=e+20*256)&(t[1:]<=min(e+240*256,nxt-20*256)))[0][:128]
            ck(len(ix)==len(jx)==128,'master_support')
            ck(np.all(np.diff(ix)==1) and np.all(np.diff(jx)==1),'continuity')
            ck(all(np.all((dt[j]>=.25)&(dt[j]<=2)&(typ[j]==1)&(typ[j+1]==1)) for j in (ix,jx)),'declared_interval_range')
            ck(x['split']==('TRAIN' if i<=6 else 'CAL' if i<=9 else 'HELD'),'subject_split')
            for h in (48,80,128):
                pre=dt[ix[-h:]];post=dt[jx[:h]]
                ck(abs(math.fsum(pre)-x['durations'][str(h)][0])<1e-12 and abs(math.fsum(post)-x['durations'][str(h)][1])<1e-12,'duration_not_count')
                ck(abs(math.fsum(post)/h-math.fsum(pre)/h-x['deltas']['DIRECT'][f'{h}/mean'])<1e-12,'direct_RR_delta')
                for side in ('PRE','POST'):
                    v=x['views'][str(h)][side];ck(len(v)==29,'29_fields')
                    ck(all(z['temporal_qualification']=='NOT_QUALIFIED_UNDECLARED_ORDER' for z in v.values()),'beat_index_not_uniform_clock')
    ck(total==42413==r['source_beat_count'],'source_beat_count')
    rows=d['rows'];train=[x for x in rows if x['split']=='TRAIN'];cal=[x for x in rows if x['split']=='CAL'];held=[x for x in rows if x['split']=='HELD'];labels=('Walking','2-Back')
    diag={}
    for mode in ('F3','DIRECT'):
        fields=[];scales=[]
        for k in sorted(train[0]['deltas'][mode]):
            v=[x['deltas'][mode][k] for x in train]
            if any(x is None for x in v):continue
            span=max(v)-min(v)
            if span<=32*np.spacing(max(abs(x) for x in v)):continue
            fields.append(k);scales.append(span)
        ck(fields==r['outputs'][mode]['catalogue']['fields'],'train_only_coordinates')
        mat=np.array([[x['deltas'][mode][k] for k in fields] for x in train])/scales
        def calc(x):
            v=[x['deltas'][mode][k] for k in fields]
            if any(z is None for z in v):return None,None
            delta=np.abs(mat-np.array(v)/scales);m=np.max(delta,axis=1);res={}
            for k in labels:
                ids=[i for i,z in enumerate(train) if z['label']==k];j=min(ids,key=lambda t:m[t]);res[k]=(float(m[j]),fields[int(np.argmax(delta[j]))])
            return res,delta
        radii={}
        for label in labels:
            valid=[z[label][0] for x in cal if x['label']==label and (z:=calc(x)[0]) is not None]
            radii[label]=max(valid)
        ck(radii==r['outputs'][mode]['catalogue']['radii'],'CAL_only_radii')
        decisive=Counter();distance_failure=Counter();pr=[];nearest=Counter()
        for x,z in zip(held,d['predictions'][mode]):
            dist,_=calc(x)
            if dist is None:pred=[]
            else:
                pred=[k for k in labels if dist[k][0]<=radii[k]]
                if x['label'] not in pred:decisive[dist[x['label']][1]]+=1
                if not pred:distance_failure['outside_both']+=1
                best=min(q[0] for q in dist.values());win=[k for k in labels if dist[k][0]==best]
                nearest['available']+=1;nearest['contains_true']+=x['label'] in win;nearest['unique_correct']+=len(win)==1 and win[0]==x['label']
            ck(pred==z['pred'],'catalogue_set')
            pr.append((x['label'],pred))
        n=len(pr);covered=sum(k in p for k,p in pr);single=[(k,p) for k,p in pr if len(p)==1];correct=sum(k in p for k,p in single)
        m=r['outputs'][mode]['metrics']
        ck(m['covered_true']==covered and m['singleton']==len(single) and m['singleton_correct']==correct,'catalogue_summary')
        diag[mode]={'max_coordinate_on_failed_true_label':dict(decisive),'outside_both':distance_failure['outside_both'],'forced_nearest_descriptive':dict(nearest),'nonconformity_scope':'exploratory: argmax coordinate of closest true-label prototype; no feature selection or recalibration'}
    signs=Counter()
    for x,z in zip(held,d['predictions']['DIRECT_SIGN']):
        val=x['deltas']['DIRECT']['128/mean'];expected=['Walking'] if val<0 else ['2-Back'] if val>0 else []
        ck(expected==z['pred'],'DIRECT_SIGN')
        signs[x['label']+'/'+('correct' if x['label'] in expected else 'wrong')]+=1
    ck(r['event_support_gate'] and not r['joint_gate'],'joint_failed')
    return {'assertions':sum(counter.values()),'checks':dict(counter),'exploratory_dominant_rejection_coordinate':diag,'direct_sign_error_by_activity':dict(signs),'scope':'independent MIT decoding, source/support, RR time, signed catalogue distances, thresholds and set outcomes; no per-subject evidence included'}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('data','detail','result','output'):p.add_argument('--'+k,required=True)
    a=p.parse_args();Path(a.output).write_text(json.dumps(run(a.data,a.detail,a.result),indent=2,sort_keys=True)+'\n')
