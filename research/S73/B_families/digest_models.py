from run import *
def ah(h,a):
 a=np.asarray(a);h.update(str(a.dtype).encode());h.update(str(a.shape).encode());h.update(np.ascontiguousarray(a).tobytes())
def digest(m):
 h=hashlib.sha256();h.update(type(m).__name__.encode());ah(h,m.classes_);h.update(str(m.n_features_in_).encode())
 if hasattr(m,'coef_'):
  ah(h,m.coef_);ah(h,m.intercept_)
 else:
  for est in m.estimators_:
   tr=est.tree_
   for name in ('children_left','children_right','feature','threshold','value','impurity','n_node_samples','weighted_n_node_samples'):
    ah(h,getattr(tr,name))
 return h.hexdigest()
obj=pickle.loads((P/'DEV_MODELS.pkl').read_bytes());d={}
for key,m in obj['models'].items():
 d['/'.join(map(str,key))]={'digest':digest(m) if m is not None else None,'threshold':obj['thresholds'].get(key)}
dump(P/'MODEL_DIGESTS.json',d)
