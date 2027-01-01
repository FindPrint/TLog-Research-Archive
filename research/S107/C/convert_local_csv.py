"""Copy official digit rows to local named-column CSV without altering values, never overwrite."""
import csv,pathlib,sys
def convert(source,destination):
 source=pathlib.Path(source).resolve(); destination=pathlib.Path(destination).resolve()
 if source==destination:raise ValueError('source equals destination')
 rows=[]
 with source.open(newline='') as f:
  for i,row in enumerate(csv.reader(f),1):
   if len(row)!=65:raise ValueError(f'row {i}: expected 65 fields')
   x=[int(v) for v in row]
   if not all(0<=v<=16 for v in x[:64]) or not 0<=x[-1]<=9:raise ValueError(f'row {i}: invalid range')
   rows.append(x)
 if not rows:raise ValueError('empty input')
 with destination.open('x',newline='') as f:
  w=csv.writer(f);w.writerow([f'block_r{r}_c{c}' for r in range(8) for c in range(8)]+['digit_label']);w.writerows(rows)
 return len(rows)
if __name__=='__main__':print(convert(sys.argv[1],sys.argv[2]))
