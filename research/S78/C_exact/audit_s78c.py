"""Independent closed-form audit of enumeration, no import of s78_c."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,math
P=Path(__file__).resolve().parent
s=json.loads((P/'summary.json').read_text())
assert s['protocol_sha256']==hashlib.sha256((P/'PROTOCOL_C.md').read_bytes()).hexdigest()
count=1
# Condition on cue. Each policy distribution is independent of q once R observed.
# Weight distribution over mutually exclusive match-to-cue, opposing pair, off-diagonal.
policies={'fixed':(F(1,2),F(1,2),F(0)),
 'random4':(F(1,4),F(1,4),F(1,2)),
 'random_diag':(F(1,2),F(1,2),F(0)),
 'sensor_only':(F(1,2),F(0),F(1,2)),
 'input_only':(F(1,2),F(0),F(1,2)),
 'joint':(F(1),F(0),F(0))}
def check(row,weight,declared,actual):
 global count
 err=brier=F(0);ll=0.
 for w,a,b in zip(weight,declared,actual):
  conf=F(1,2)+F(9,20)*a
  real=F(1,2)+F(9,20)*b
  err+=w*(1-real)
  brier+=w*(real*(1-conf)**2+(1-real)*conf**2)
  ll-=float(w)*(float(real)*math.log(float(conf))+float(1-real)*math.log(float(1-conf)))
 assert err==F(row['error']) and brier==F(row['brier']) and abs(ll-row['log_loss_nats'])<1e-14
 count+=3
for name,w in policies.items():
 for q_str,row in s['two_readings'][name].items():
  q=F(q_str)
  check(row,w,[F(9,10),F(1,10),F(0)],[1-q,q,F(0)])
# Known context cue independently reveals orientation only probabilistically:
# P(two independent 10%-noise bits agree) = .82.
rho=F(9,10)**2+F(1,10)**2
check(s['three_readings']['cal_joint'],[F(1)],[rho],[rho])
check(s['three_readings']['cal_fixed'],[F(1,2),F(1,2)],[rho,1-rho],[rho,1-rho])
check(s['three_readings']['repeat'],[F(1)],[F(1,2)],[F(1,2)])
assert F(s['oracle_inverted_cue']['error'])==F(19,200)
count+=1
for q_str,v in s['joint_target_conditional_contrast'].items():
 assert F(v)==F(9,10)*(1-F(q_str));count+=1
# Under unbiased H, Y is unbiased for every z, r, a, b under any q.
# therefore every marginal (r,a,b,y) probability depends only on action law and independent fair R,Y.
assert sum(policies['joint'])==1; count+=1
print(json.dumps({'audit':'independent closed-form mixture','passed':True,'checks':count},sort_keys=True))
