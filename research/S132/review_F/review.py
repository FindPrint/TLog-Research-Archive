import json,hashlib,math,collections,itertools
from pathlib import Path
from fractions import Fraction as F
from scipy.integrate import quad
from scipy.special import gammaln
P=Path(__file__).resolve().parents[1]
C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sign(x):return int(x>0)-int(x<0)
for folder in ('F','G'):
 for line in (P/folder/'SHA256SUMS.txt').read_text().splitlines():
  h,n=line.split();eq(sha(P/folder/n),h,'manifest')
j=json.loads((P/'F/results.json').read_text());rows=j['cases'];eq(len(rows),6000,'cases')
seen=set();families={};tally=collections.Counter()
def axes(D,name):
 if name.startswith('iso'):return [int(name[-1])]*D
 if name=='half2_4':return [2]*((D+1)//2)+[4]*(D//2)
 return list(itertools.islice(itertools.cycle([1,2,4]),D))
def weights(D,n):
 if n=='alternating':return [F(-1 if i%2==0 else 1,2) for i in range(D)]
 return [dict(neg=F(-1,2),zero=F(0),pos=F(1,2))[n]]*D
for r in rows:
 D,name,w,p,q=r['D'],r['profile'],r['weight'],r['p'],F(r['q'])
 key=(D,name,w,p,q);ck(key not in seen,'unique');seen.add(key)
 aa=axes(D,name);bb=weights(D,w)
 # Use exponent of Jacobian times field density directly in a common rational denominator.
 L=math.lcm(*aa);H=F(sum(L//a for a in aa),L)
 HW=F(sum(int(2*(1+b))*(L//a) for a,b in zip(aa,bb)),2*L)
 B=HW-H;Rg=F(p,p-2);Rt=q+1-B
 y=H-p*(H-1)/2; s=q+1-HW
 eq(H,F(r['H']),'H');eq(HW,F(r['HW']),'HW');eq(B,F(r['B']),'B')
 eq(Rg,F(r['RG']),'RG');eq(Rt,F(r['RET']),'RET')
 eq(sign(-y),r['RG_sign'],'RG_sign');eq(sign(-s),r['RET_sign'],'return_sign')
 qm=F(2,p-2)+B
 eq(Rg-Rt,qm-q,'threshold_difference')
 if qm>=0:eq(qm+1-B,Rg,'qm_identity')
 families[key[:-1]]=qm
 x,y1=r['RG_sign'],r['RET_sign'];tally['same' if x==y1 else 'opposite' if x*y1==-1 else 'one_zero']+=1
eq(len(families),1000,'profiles');eq(dict(tally),j['sign_comparison'],'sign_tally')
qual=collections.Counter('qmatch_admissible' if q>=0 else 'qmatch_negative' for q in families.values());eq(dict(qual),j['qualifications'],'qm_tally')
# p3/6/8 examples (a=2, beta=0). D may be noninteger, these are canonical real thresholds, not measured spatial dimensions.
examples=[]
for p in (3,6,8):
 H=F(p,p-2);D=2*H;q=F(2,p-2)
 eq(H,q+1,'example');eq(H-p*(H-1)/2,F(0),'example')
 examples.append({'p':p,'R_D':str(D),'q':str(q)})
# Quadrature in u=k^(1+beta) removes endpoint power; independent of author's log-coordinate truncation.
maxheat=0.;maxmoment=0.;nheat=nmom=0
def factor(a,b,c,t):
 ex=float(F(a)/(1+b))
 scale=2/float(1+b)
 return scale*quad(lambda u:math.exp(-t*c*u**ex),0,math.inf,epsabs=1e-11,epsrel=1e-11,limit=300)[0]
for D in (1,3,6,10):
 for name in ('iso1','iso2','iso4','half2_4','cyclic1_2_4'):
  aa=axes(D,name);bb=weights(D,'alternating');HW=sum((1+b)/a for a,b in zip(aa,bb))
  for t in (.5,1.,2.,4.):
   vv=math.prod(factor(a,b,1+i/10,t) for i,(a,b) in enumerate(zip(aa,bb)))
   # Gamma law in logarithm for stability; t power separate.
   logC=sum(math.log(2/a)+gammaln(float((1+b)/a))-float((1+b)/a)*math.log(1+i/10) for i,(a,b) in enumerate(zip(aa,bb)))
   want=math.exp(logC-float(HW)*math.log(t));e=abs(vv/want-1);maxheat=max(maxheat,e);ck(e<1e-8,'heat');nheat+=1
  for q,T in itertools.product((0,1,2),(2,4,16)):
   s=F(q+1)-HW;v=quad(lambda u:math.exp(float(s)*u),0,math.log(T),epsabs=1e-11,epsrel=1e-11)[0]
   formula=math.log(T) if s==0 else math.expm1(float(s)*math.log(T))/float(s)
   e=abs(v/formula-1);maxmoment=max(maxmoment,e);ck(e<1e-8,'moment');nmom+=1
   # Positive gap: for t>=1, t^(q-HW) <= t^q; integral from 1 to infinity bounded by integer gamma moment q!/kappa^(q+1).
   bound=math.factorial(q)/(.2**(q+1))
   wgap=quad(lambda u:math.exp(float(s)*u-.2*math.exp(u)),0,math.log(1e5),epsabs=1e-10)[0]
   small=quad(lambda u:math.exp(float(s)*u-.2*math.exp(u)),0,math.log(T))[0]
   ck(0<small<wgap<=bound and small<v,'gap_bound')
eq(nheat,j['quadrature_points'],'heat_count');eq(nmom,j['moment_points'],'moment_count')
out={'checks':dict(C),'total':sum(C.values()),'sign_comparison':dict(tally),'qualifications':dict(qual),'examples':examples,'independent_heat_max_rel':maxheat,'independent_moment_max_rel':maxmoment,'scope':'new variable substitution for independent quadrature; exact rational profiles, signs and gap bound; no data source measurements'}
Path(__file__).with_name('review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
