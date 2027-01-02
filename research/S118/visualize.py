"""Generate a deterministic data-only chart from S118-C and S118-D JSON."""
import argparse,json,html
from pathlib import Path
def draw(c,d):
    w,h=1150,680
    e=[]
    def text(x,y,s,size=17,color="#27364a",weight="normal",anchor="start"):
        e.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(s))}</text>')
    def line(x,y,x2,y2,color="#c1ccd9",width=1):
        e.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')
    def rect(x,y,w,h,color,r=0):
        e.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
    rect(0,0,w,h,"#f5f7fb"); rect(28,25,1094,95,"#192d46",12)
    text(49,60,"TLog S118 | Les signes et l’acquisition comptent",29,"white","bold")
    text(49,91,"Deux bancs synthétiques indépendants • V3.6.0 gelée • pas de validation physique universelle",16,"#cbd9e9")
    rect(28,140,532,468,"white",12);rect(580,140,542,468,"white",12)
    text(48,176,"C · Vibrations : coût égal",22,weight="bold")
    text(48,202,"Brier sur 32 groupes réservés · Robust · plus bas = mieux",15)
    s=c["results"]["Robust"]["scores"]
    # scale fixed 0-0.35
    x0=180; scale=330/.35; y0=243
    for tick in range(8):
        v=tick*.05; x=x0+v*scale;line(x,230,x,508)
        text(x,528,f"{v:.2f}",12,anchor="middle")
    for i,(m,label) in enumerate([("LR","Logistique"),("ET","ExtraTrees")]):
        y=y0+i*124
        text(48,y+28,label,15,weight="bold")
        for k,(variant,col) in enumerate([("AR","#b15a4d"),("AC","#237c73")]):
            value=s[f"{variant}/PHYS/{m}"]["brier"]
            yy=y+k*36
            rect(x0,yy,value*scale,26,col,3)
            text(x0+value*scale+5,yy+19,f"{value:.3f}",15)
    rect(48,553,12,12,"#b15a4d");text(67,565,"Redondant",14)
    rect(188,553,12,12,"#237c73");text(208,565,"Complémentaire",14)
    text(48,589,"Même nombre de points/flux ; coût matériel non mesuré.",13)
    text(600,176,"D · Contexte et orientation",22,weight="bold")
    text(600,202,"Pentes médianes dans les scénarios synthétiques CTX",15)
    q=d["Q3_interventional_and_context"]
    center=853;scale2=220
    for v in [-1,-.5,0,.5,1]:
        x=center+scale2*v;line(x,230,x,457,"#c1ccd9" if v else "#506783",2 if v==0 else 1)
        text(x,480,f"{v:g}",12,anchor="middle")
    for i,(key,label,col) in enumerate([
        ("negative_context_median","Contexte −","#b15a4d"),("positive_context_median","Contexte +","#237c73"),("pooled_slope_median","Groupé","#6a7e98")]):
        val=q[key];y=256+i*68
        text(603,y-6,label,14,weight="bold")
        rect(min(center,center+val*scale2),y,abs(val)*scale2,28,col,3)
        text(center+val*scale2+(6 if val>=0 else -6),y+20,f"{val:+.3f}",15,anchor="start" if val>=0 else "end")
    text(601,527,"La lecture groupée masque une grande partie",15,weight="bold")
    text(601,550,"des effets opposés. Une mesure instrumentale peut",14)
    text(601,574,"pourtant reproduire les mêmes profils.",14)
    text(30,646,"Sources : S118-C/results.json · S118-D/result.json. Données simulées ; aucune causalité réelle certifiée.",14)
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1150" height="680" viewBox="0 0 1150 680" font-family="DejaVu Sans, sans-serif" role="img" aria-label="S118 comparaisons Brier et pentes signées">'+''.join(e)+'</svg>\n'
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("c",type=Path);p.add_argument("d",type=Path);p.add_argument("out",type=Path);a=p.parse_args()
    a.out.write_text(draw(json.loads(a.c.read_text()),json.loads(a.d.read_text())))
