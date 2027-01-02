import json,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
j=json.loads(Path(a.results).read_text());Path(a.output).write_text(json.dumps({'gates':j['gates'],'summary':j['summary']},sort_keys=True,indent=2)+'\n')
