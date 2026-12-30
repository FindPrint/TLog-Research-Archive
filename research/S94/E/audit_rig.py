"""Read only sheet cells and CSV rows; no publisher metadata or raw data redistribution."""
import csv, io, re, json, hashlib, zipfile, pathlib, sys
from decimal import Decimal
from xml.etree import ElementTree as ET
root=pathlib.Path(__file__).resolve().parent
path=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else root/'source_private/rig.zip'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='feeaa1858a7ce95a01de27469a379570f85202d6f6dc470ab95eebcb2a5bcb01'
def parse_xlsx(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None
  ss=[]
  if 'xl/sharedStrings.xml'in z.namelist():
   for el in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('{*}si'):ss.append(''.join(t.text or '' for t in el.iter() if t.tag.endswith('}t')))
  rows=[]
  for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//{*}sheetData/{*}row'):
   out={}
   for c in row.findall('{*}c'):
    col=re.match(r'[A-Z]+',c.attrib['r']).group();v=c.find('{*}v')
    if v is None: continue
    out[col]=ss[int(v.text)] if c.get('t')=='s' else v.text
   rows.append(out)
  return rows
def parse_csv(raw):
 rows=[]
 for r in csv.reader(io.StringIO(raw.decode('utf-8-sig'))):
  rows.append({chr(ord('A')+i):v for i,v in enumerate(r)})
 return rows
def numeric(r,col):
 try: return Decimal(r[col])
 except (KeyError, ValueError, ArithmeticError):return None
from collections import Counter
result={}
with zipfile.ZipFile(path) as z:
 for n in z.namelist():
  if not n.endswith(('.csv','.xlsx')):continue
  rows=parse_xlsx(z.read(n)) if n.endswith('.xlsx') else parse_csv(z.read(n))
  name=n.rsplit('/',1)[1]
  vals=[]
  for row in rows[2:]:
   t=[numeric(row,i) for i in "ABCD"]
   if any(v is None or not v.is_finite() for v in t):continue
   if not (0<=t[0]<24 and 0<=t[1]<60 and 0<=t[2]<60 and 0<=t[3]<1.001):raise ValueError("timestamp out of expected seconds")
   v=numeric(row,'K' if 'pressure' in name else 'E')
   if v is None or not v.is_finite():continue
   vals.append((t[0]*3600+t[1]*60+t[2]+t[3],v))
  times=[t for t,v in vals];dt=[b-a for a,b in zip(times,times[1:])]
  info={'rows_total_including_headers':len(rows),'valid_timestamp_value_rows':len(vals),'duplicate_timestamp_rows':len(times)-len(set(times)),'nonpositive_steps':sum(d<=0 for d in dt),'duration_seconds':float(times[-1]-times[0]) if times else None}
  if dt:info['median_step_seconds']=float(sorted(dt)[len(dt)//2])
  if 'leakage' in name:
   mask=[v>0 for t,v in vals];info['positive_count_rows']=sum(mask);info['positive_runs']=sum(v and (i==0 or not mask[i-1]) for i,v in enumerate(mask));info['first_positive_elapsed_s']=float(next(t for (t,v) in vals if v>0)-times[0]) if any(mask) else None
  result[name]=info
print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
