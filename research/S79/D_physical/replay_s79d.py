# Run in extracted archive with frozen monolith and original source installed locally.
import argparse,json
from pathlib import Path
import s79d
p=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--n',type=int,default=4);a=ap.parse_args()
s79d.init()
# deterministic held witness records from already frozen HELD rows (no refit)
res=json.loads((p/'HELD.json').read_text())
ids=[0,10,30,60][:a.n]
for i in ids:
 row=res[i]
 assert s79d.record(row['index'])==row,('witness mismatch',row['index'])
print(json.dumps({'exact_records_replayed':len(ids),'exact_batteries':len(ids)*12,'passed':True},sort_keys=True))
