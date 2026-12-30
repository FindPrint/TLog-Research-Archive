"""S95-A separate C8 support audit through actual s57 joint role contract."""
import run, json, copy
rows=json.loads((run.HERE/'HELD.json').read_text())
result=[]
for r in rows:
 for view in run.VIEWS:
  roles=run.VIEWS[view]
  # Physical-ish simulation time coordinate in seconds, declared unique clock.
  # Axis is a coordinate role; the role refers to metadata, not a new sensor.
  specs=[dict(name=k,values=list(range(192)) if k=='axis' else r['signals'][k],timestamps=list(range(192)),timestamp_unit='s',ordered=True,clock_id='synthetic_clock',unit='s' if k=='axis' else 'simulation-unit') for k in ['axis',*roles]]
  req=dict(name=view,target='Y',axis='axis',controls=['U'],fluxes=[roles[2]],min_common_valid=192)
  details={}
  for stress in ['CLEAN','MISSING','GAP','CLOCK','DUPLICATE']:
   q=copy.deepcopy(specs)
   if stress=='MISSING':q[-1]['values'][100]=None
   if stress=='GAP':q[-1]['values'].pop(100);q[-1]['timestamps'].pop(100)
   if stress=='CLOCK':q[-1]['clock_id']='other'
   if stress=='DUPLICATE':q[-1]['timestamps'][100]=q[-1]['timestamps'][99]
   try:
    z=run.m.s57_multiflux_contract(q,pairs=[],joint_sets=[req])['joints'][0]
    details[stress]={'support_status':z['support_status'],'common_valid':z['common_valid_count'],'physical_qualification':z['physical_qualification']}
    assert z['physical_qualification']=='NOT_ESTABLISHED'
   except ValueError as e:details[stress]={'support_status':'VALUEERROR','reason':str(e)}
   assert (details[stress]['support_status']=='AVAILABLE_JOINT_SUPPORT_ONLY')==(stress=='CLEAN'),details
  result.append(dict(world=r['world'],state=r['state'],view=view,details=details))
run.write('C8_AUDIT.json',result)
print(len(result),'clean cases,',4*len(result),'refusals')
