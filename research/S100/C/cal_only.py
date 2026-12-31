"""Run model fits with DEV and CAL only; report is frozen before HELD."""
import run as r
a,b=r.eval_models(r.load(r.P/'DEV.json'),{'CAL':r.load(r.P/'CAL.json')})
r.write(r.P/'CAL_ONLY_RESULTS.json',a)
r.write(r.P/'CAL_ONLY_PRED.json',b)
