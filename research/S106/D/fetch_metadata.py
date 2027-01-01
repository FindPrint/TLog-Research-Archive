"""Retrieve only public documentation, index and eight gel-selected headers.
No .dat, clinical/participant summary, personal per-subject marker tables or signal access.
Keep the destination private and do not redistribute it.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,subprocess,re
BASE='https://physionet.org/'
VERSION='cerebral-vasoreg-diabetes/1.0.0/'
PREFIX='Data/Labview/Converted/Sit-to-stand/'
DOCS={
'RECORDS':'files/'+VERSION+'RECORDS',
'GE-71_Protocol.pdf':'files/'+VERSION+'GE-71_Protocol.pdf',
'GE-71_File_and_channels.csv':'files/'+VERSION+'Data_Description/GE-71_File_and_channels.csv',
'listing_sit.html':'content/'+VERSION+PREFIX,
'listing_Data_Description_.html':'content/'+VERSION+'Data_Description/',
}
class Links(HTMLParser):
    def __init__(self): super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            href=dict(attrs).get('href','')
            if href.startswith('/files/'+VERSION) and href.endswith('?download'):
                self.links.append(unquote(href[len('/files/'+VERSION):-len('?download')]))
def links(path):
    p=Links();p.feed(path.read_text());return p.links

def select(dest):
    records=[x.strip()+'.hea' for x in (dest/'RECORDS').read_text().splitlines() if x.startswith(PREFIX)]
    headers=[x for x in links(dest/'listing_sit.html') if x.startswith(PREFIX) and x.endswith('.hea')]
    if set(records)!=set(headers):raise ValueError('RECORDS_DIRECTORY_MISMATCH')
    for path in headers:
        if not re.fullmatch(re.escape(PREFIX)+r'[A-Za-z0-9_.-]+\.hea',path):
            raise ValueError('UNEXPECTED_RECORD_PATH')
    return sorted(set(headers),key=lambda p:hashlib.sha256(('S106-D-R0:'+p).encode()).digest())[:8]

def get(path,out):
    if out.exists():raise ValueError('DESTINATION_EXISTS')
    subprocess.run(['curl','-fLsS','--max-time','90',BASE+path,'-o',str(out)],check=True)

def fetch(dest):
    dest.mkdir(parents=True,exist_ok=False)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda x:get(x[1],dest/x[0]),DOCS.items()))
    paths=select(dest); folder=dest/'samples';folder.mkdir()
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda path:get('files/'+VERSION+path,folder/Path(path).name),paths))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dest',type=Path,required=True)
    fetch(p.parse_args().dest)
