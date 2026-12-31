from run import *
# Exact power-of-two change of unit (normal finite arithmetic)
x=np.array([.25,np.nextafter(.25,np.inf),.25,np.nextafter(.25,-np.inf)])
y=np.array([.25,.25,.25,.25]);test=.26-.25
out=[]
for e in [-20,0,20]:
    x1=np.ldexp(x,e);y1=np.ldexp(y,e);d=x1-y1;q=np.array([rad(a)+rad(b)+rad(c) for a,b,c in zip(x1,y1,d)])
    physical=np.ldexp(test,e);out.append({'power2':e,'range':float(np.ptp(d)),'max_radius':float(q.max()),'unresolved':bool(np.ptp(d)<=2*q.max()),'floor_standardized_test':float(physical/max(d.std(),1e-6))})
assert all(r['unresolved'] for r in out)
dump(P/'UNIT_WITNESS.json',out)
