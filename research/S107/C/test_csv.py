import tempfile,pathlib,csv,json
from convert_local_csv import convert
checks=0
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d); source=p/'synthetic.tra';dest=p/'synthetic.csv';values=[i%17 for i in range(64)]+[4]
 source.write_text(','.join(map(str,values))+'\n')
 assert convert(source,dest)==1;checks+=1
 rows=list(csv.reader(dest.open()));assert len(rows)==2 and len(rows[0])==65;checks+=1
 assert rows[0][:3]==['block_r0_c0','block_r0_c1','block_r0_c2'] and rows[0][-1]=='digit_label';checks+=1
 assert list(map(int,rows[1]))==values;checks+=1
 for src,dst in [(source,source),(source,dest)]:
  try:convert(src,dst);raise AssertionError('must refuse')
  except (FileExistsError,ValueError):checks+=1
 source.write_text('1,2,3\n')
 try:convert(source,p/'bad.csv');raise AssertionError('must refuse')
 except ValueError:checks+=1
 assert not (p/'bad.csv').exists();checks+=1
print(json.dumps({'assertions':checks,'status':'PASS','synthetic_only':True},sort_keys=True))
