#!/usr/bin/env python3
"""Independent checks for the descriptive visualization artifact and strict CLI."""
import copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET
from visualize import render,plt
P=Path(__file__).resolve().parent
checks={}
def ck(k,b):
    checks[k]=bool(b)
    assert b,k
def run(d):
    fig,m=render(d);plt.close(fig);return m
def refuses(k,d):
    try:run(d)
    except (ValueError,TypeError,KeyError,FloatingPointError):ck(k,True)
    else:ck(k,False)
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    G=P/"gallery";I=P/"inputs";ud=read(G/"fixture_unordered_input.json");od=read(G/"fixture_ordered_input.json")
    m=run(ud);rng=np.random.default_rng(73);u=copy.deepcopy(ud)
    u["values"]=u["values"][::-1];ck("unordered_reverse",run(u)==m)
    u["values"]=np.asarray(u["values"])[rng.permutation(len(u["values"]))].tolist();ck("unordered_permutation",run(u)==m)
    ck("retained_support",m["retained_n"]==420 and m["nominal_n"]==768 and m["n_eff"] is None)
    u["values"]=[[0,0],[0,0],[1,0]];a=run(u);ck("duplicates_not_deduplicated",a["duplicate_retained"]==1 and a["zero_distances"]==2)
    u["values"]=[[0,0],[1,0],[2**53+1,1]];refuses("lossy_integer_refused",u)
    u["values"]=[[0,0],[1,0],[None,1]];refuses("nonfinite_cloud_refused",u)
    u["values"]=[[0,0],[1,0],[2,1]];u["truth"]=1;refuses("truth_refused",u)
    v=copy.deepcopy(od);m=run(v)
    ck("missing_rows_not_compacted",m["n_finite"]==176 and m["n_raw"]==180 and m["adjacent_pairs"]==174)
    ck("missing_windows",any(w["status"]=="MISSING" and w["peak"] is None for w in m["windows"]))
    for w in m["windows"]:
        if w["status"]=="DESCRIPTIVE":ck("end_support_"+str(w["n"])+"_"+str(w["end"]),w["start"]<w["end"] and w["duration"]>0)
    v["t"][20]=v["t"][19];refuses("duplicate_clock_refused",v)
    v=copy.deepcopy(od);v["t"][20]+=.001;mm=run(v);ck("irregular_windows_not_fft",any(w["status"]=="IRREGULAR_OR_UNRESOLVED" and w["peak"] is None for w in mm["windows"]))
    v=copy.deepcopy(od);v["values"]=[1]*180;mm=run(v);ck("constant_no_peak",all(w["peak"] is None for w in mm["windows"]))
    s=read(I/"B_scale.json");m=run(s);ck("trapezoid_independent",np.allclose(m["integral"],np.r_[0,np.cumsum(np.diff(np.log(s["L"]))*(np.asarray(m["delta"][:-1])+m["delta"][1:])/2)]))
    v=copy.deepcopy(s);v["local"][2]=None;mm=run(v);ck("missing_not_integrated_across",all(z is None for z in mm["integral"][2:]))
    v=copy.deepcopy(s);v["L"][0]=0;refuses("nonpositive_scale_refused",v)
    v=copy.deepcopy(s);v["quantity"]="dimension";refuses("untyped_scale_refused",v)
    for name,num in [("C_signed",78),("C_conditional",77)]:
        d=read(I/(name+".json"));mm=run(d);ck(name,mm["available_cells"]==num and mm["total_cells"]==87)
        d["status"][0][0]="WITHHELD";ck(name+"_mask",run(d)["available_cells"]==num-1)
    with tempfile.TemporaryDirectory() as td:
        t=Path(td);inp=G/"fixture_ordered_input.json";before=sha(inp);out=t/"test"
        cmd=[sys.executable,str(P/"visualize.py"),str(inp),str(out)]
        cp=subprocess.run(cmd,capture_output=True);ck("cli_ok",cp.returncode==0 and not cp.stdout)
        ck("cli_json",read(out.with_suffix(".json"))["input_sha256"]==before)
        ck("cli_no_input_change",sha(inp)==before)
        ck("cli_refuse_existing_output",subprocess.run(cmd,capture_output=True).returncode!=0)
        # Frozen extract gallery replay (PNG/SVG and JSON exact in this environment).
        replay=t/"replay"
        cp=subprocess.run([sys.executable,str(P/"gallery.py"),"--out",str(replay)],capture_output=True)
        ck("gallery_replay_ok",cp.returncode==0)
        for f in sorted(G.iterdir()):
            ck("gallery_exact_"+f.name,sha(f)==sha(replay/f.name))
    for f in G.glob("*.png"):
        with Image.open(f) as im:im.verify()
        ck("png_"+f.name,True)
    for f in G.glob("*.svg"):
        ck("svg_"+f.name,ET.parse(f).getroot().tag.endswith("svg"))
    obj={"checks":checks,"count":len(checks),"all_passed":all(checks.values()),"scope":"software and visual provenance only; no scientific adoption"}
    (P/"audit.json").write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
    print(json.dumps({"count":len(checks),"all_passed":True}))
if __name__=="__main__":main()
