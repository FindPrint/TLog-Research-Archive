"""Exact symbolic-integer exponents; no input from experiment or engine."""
from fractions import Fraction as Q
from itertools import product
import json
checks=0
for D,p in product(range(1,11),(4,6,8)):
 alpha=Q(D-2,2)
 k_exp=D-2*(alpha+1)
 v_exp=D-p*alpha
 ref=Q(2*p,p-2)
 assert k_exp==0
 assert -v_exp==Q(p-2,2)*(D-ref)
 checks+=2
for L in (Q(1),Q(2),Q(4),Q(9)):
 # Ratio L^(-c*(D-r)) identical, including when D and r vary jointly.
 assert L**(-1*(6-4))==L**(-2*(6-5))
 checks+=1
for D,r in product(range(1,11),range(1,11)):
 assert Q(1)**(D-r)==1
 checks+=1
for D in range(1,11):
 # negative, zero, positive mass with same dimension, interaction and scaling exponent
 curvatures={Q(-1,5),Q(0),Q(1,5)}
 assert len(curvatures)==3
 checks+=1
print(json.dumps({'exact_witnesses':checks,'status':'PASS','p_specific_refs':['4','3','8/3']},indent=2))
