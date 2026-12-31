from pathlib import Path
import argparse,json,math,hashlib,collections
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--source',default='viscosity.json');p.add_argument('--out',default='RESULTS.json');a=p.parse_args()
raw=Path(a.source).read_bytes(); data=json.loads(raw); rows=collections.defaultdict(lambda:collections.defaultdict(list)); counts={}; refusal=collections.Counter(); inputs={}; all_etas=[]
for ds in data['PureOrMixtureData']:
    did=ds['nPureOrMixtureDataNumber'];cid=ds['Component'][0]['RegNum']['nOrgNum']
    prop=ds['Property'][0];m=prop['Property-MethodID']['PropertyGroup']['TransportProp']; unc=prop['CombinedUncertainty']
    method='wire' if m['eMethodName']=='Vibrating wire viscometry' else 'sphere' if m['eMethodName']=='Falling or rolling sphere viscometry' else None
    assert method and m['ePropName']=='Viscosity, Pa*s' and unc['nCombUncertLevOfConfid']==95 and ds['PhaseID'][0]['ePhase']=='Liquid'
    assert ds['Variable'][0]['VariableID']['VariableType']['eTemperature']=='Temperature, K' and ds['Variable'][1]['VariableID']['VariableType']['ePressure']=='Pressure, kPa'
    counts[str(did)]={'compound':cid,'method':method,'n':len(ds['NumValues']),'uncertainty':unc['eCombUncertEvalMethod']}
    for row in ds['NumValues']:
        V={z['nVarNumber']:z['nVarValue'] for z in row['VariableValue']}
        q=row['PropertyValue'][0]
        T,P,eta,u=V.get(1),V.get(2),q.get('nPropValue'),q.get('CombinedUncertainty',{}).get('nCombExpandUncertValue')
        if not all(isinstance(z,(int,float)) and math.isfinite(z) and z>0 for z in (T,P,eta,u)):
            refusal['missing_or_nonpositive']+=1;continue
        rows[(cid,T)][method].append((P,eta,u))
        all_etas.append(u/eta)
models=['constant','barus','power','marginal','piecewise']
def fit(x,y,z):
    # dimensionless pressure ratios; positive viscosity ratios relative to first wire point
    logp=np.log(x/x[0]); logz=np.log(z/x[0]); pp=(x-x[0])/(x[-1]-x[0]); pz=(z-x[0])/(x[-1]-x[0])
    ly=np.log(y/y[0]); inv=y[0]/y
    out={'constant':np.full(len(z),np.mean(ly))+math.log(y[0]),'piecewise':np.interp(z,x,ly)+math.log(y[0])}
    for name,X,Z,R in [('barus',pp,pz,ly),('power',logp,logz,ly),('marginal',logp,logz,inv)]:
        coef=np.linalg.lstsq(np.column_stack([np.ones(len(x)),X]),R,rcond=None)[0]
        val=coef[0]+coef[1]*Z
        if name=='marginal':
            val=np.array([-math.log(v) if v>0 else math.nan for v in val])
        out[name]=val+math.log(y[0])
    return out
def predint(a,b,t,shape):
    if shape in ('power','barus'):
        return ((1-t)*a[0]+t*b[0],(1-t)*a[1]+t*b[1])
    if shape=='marginal':
        return tuple(-math.log((1-t)*math.exp(-a[j])+t*math.exp(-b[j])) for j in (0,1))
    raise AssertionError(shape)
def interval(y,u,k):
    return None if y<=k*u else (math.log(y-k*u),math.log(y+k*u))
def inter(a,b): return max(a[0],b[0])<=min(a[1],b[1])
group_results=[]; match=[]; universe=collections.Counter(); stress={str(k):collections.Counter() for k in (1,2)}
for (cid,T),methods in sorted(rows.items()):
    W=sorted(methods.get('wire',[])); S=sorted(methods.get('sphere',[])); g={'compound':cid,'temperature_K':T,'wire_n':len(W),'sphere_n':len(S)}
    if not W or not S:
        g['status']='NO_PAIRED_METHOD'; group_results.append(g);continue
    if len(set(r[0] for r in W))!=len(W) or len(set(r[0] for r in S))!=len(S):
        g['status']='DUPLICATE_PRESSURE';group_results.append(g);continue
    for pw,yw,uw in W:
        for ps,ys,us in S:
            if pw==ps:
                match.append({'compound':cid,'T':T,'overlap_95U':inter(interval(yw,uw,1),interval(ys,us,1)),'abs_relative_difference_to_wire':abs(ys-yw)/yw})
    if len(W)<5:
        g['status']='INSUFFICIENT_TRAIN';group_results.append(g);continue
    x,y,u=map(np.array,zip(*W)); inside=[r for r in S if x[0]<=r[0]<=x[-1]]
    outside=len(S)-len(inside);g['outside_support']=outside
    universe['outside_support']+=outside
    if not inside:
        g['status']='NO_HELD_SUPPORT';group_results.append(g);continue
    z,v,vu=map(np.array,zip(*inside)); pred=fit(x,y,z); truth=np.log(v)
    ok=np.logical_and.reduce([np.isfinite(pred[m]) for m in models]); universe['common_supported']+=int(ok.sum()); universe['held_inside']+=len(z)
    g.update(status='QUALIFIED_TRANSFER',pressure_range_kPa=[float(x[0]),float(x[-1])],held_inside=len(z),common_n=int(ok.sum()),
             coverage={m:int(np.isfinite(pred[m]).sum()) for m in models},mae={m:float(np.mean(np.abs(pred[m][ok]-truth[ok]))) if ok.any() else None for m in models},sum_abs={m:float(np.sum(np.abs(pred[m][ok]-truth[ok]))) for m in models})
    ri=max(y[0],y[-1])/min(y[0],y[-1]); tstar=1/math.log(ri)-1/(ri-1) if ri!=1 else .5
    # t* formula applies when declining; for ascending use reflected coordinate.
    tt=tstar if y[0]>=y[-1] else 1-tstar
    J=math.log1p(tstar*(ri-1))-tstar*math.log(ri) if ri!=1 else 0.
    g['scale_design']={'pressure_ratio':float(x[-1]/x[0]),'endpoint_eta_ratio':float(ri),'nominal_optimum_pressure_kPa':float(x[0]*(x[-1]/x[0])**tt),'J_opt':float(J),'uniform_log_eta_error_sufficient_below':float(J/4),'max_wire_expanded_relative_U':float(np.max(u/y))}
    per={str(k):collections.Counter() for k in (1,2)}
    for P,Y,U in inside:
        if P==x[0] or P==x[-1]:continue
        t=math.log(P/x[0])/math.log(x[-1]/x[0]); linear=(P-x[0])/(x[-1]-x[0]); assert 0<t<1 and 0<linear<1
        for k in (1,2):
            ia,ib,ic=interval(y[0],u[0],k),interval(y[-1],u[-1],k),interval(Y,U,k)
            if not all(v is not None for v in (ia,ib,ic)): s='INVALID_NONPOSITIVE'
            else:
                feasible=[name for name,t0 in [('power',t),('marginal',t),('barus',linear)] if inter(predint(ia,ib,t0,name),ic)]
                if max(ia[0],ib[0],ic[0])<=min(ia[1],ib[1],ic[1]): feasible.append('constant')
                s='+'.join(feasible) or 'NEITHER'
            stress[str(k)][s]+=1; per[str(k)][s]+=1
    g['hypothetical_interval_overlap_sets']=per;group_results.append(g)
valid=[g for g in group_results if g['status']=='QUALIFIED_TRANSFER' and g['common_n']]
total=sum(g['common_n'] for g in valid)
agg={'point_weighted_mae_log_eta':{m:sum(g['sum_abs'][m] for g in valid)/total for m in models},
     'equal_isotherm_mae_log_eta':{m:float(np.mean([g['mae'][m] for g in valid])) for m in models},
     'equal_compound_mae_log_eta':{m:float(np.mean([sum(g['sum_abs'][m] for g in valid if g['compound']==cid)/sum(g['common_n'] for g in valid if g['compound']==cid) for cid in sorted(set(g['compound'] for g in valid))])) for m in models}}
out={'source_sha256':hashlib.sha256(raw).hexdigest(),'dataset_inventory':counts,'n_rows':sum(v['n'] for v in counts.values()),'n_valid_rows':len(all_etas),'relative_expanded_U_range':[min(all_etas),max(all_etas)],'n_isotherms':len(rows),'status_counts':collections.Counter(g['status'] for g in group_results),'refusals':refusal,'support_counts':universe,'group_results':group_results,'aggregate':agg,
      'exact_shared_measurements':{'n':len(match),'overlap_count':sum(r['overlap_95U'] for r in match),'max_relative_diff':max((r['abs_relative_difference_to_wire'] for r in match),default=None),'mean_relative_diff':float(np.mean([r['abs_relative_difference_to_wire'] for r in match])) if match else None},
      'hypothetical_interval_overlap_sets':stress,'scientific_status':'EXPLORATORY_DISTINCT_INSTRUMENT_SAME_LAB_NOT_CERTIFIED_INTERVALS'}
Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
