"""Render report SVG from held outputs; illustrative first configuration per regime."""
from pathlib import Path
import json, math
from html import escape
P=Path(__file__).resolve().parent
g=json.loads((P/"held_groups.json").read_text())
s=json.loads((P/"held_summary.json").read_text())
W,H=1000,760
colors={"R2":"#8248a8","R4":"#16806d","R5":"#be5b13","R8":"#b14553","CROSSOVER":"#192f75"}
regimes=("dry_bending","wet_bending","dry_crossover","wet_crossover")
titles=("Flexion à sec","Flexion flottante","Croisement à sec","Croisement flottant")
out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc"><title id="title">S81-B — quatre régimes numériques</title><desc id="desc">Première configuration réservée de chaque régime; les points sont simulés et les lignes correspondent aux cinq prédicteurs gelés. Les axes sont logarithmiques.</desc><rect width="{W}" height="{H}" fill="white"/>']
def text(x,y,t,size=14,**kwargs):
    attrs=" ".join(f'{k.replace("_","-")}="{v}"' for k,v in kwargs.items())
    out.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" {attrs}>{escape(t)}</text>')
def line(x,y,X,Y,color="#ccd3dc",w=1):
    out.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{X:.2f}" y2="{Y:.2f}" stroke="{color}" stroke-width="{w}"/>')
text(40,36,"S81-B | Interaction, flexion et référence physique",24,font_weight="bold")
text(40,64,"Banc numérique — configurations réservées illustratives, pas des mesures de laboratoire.")
for j,(m,c) in enumerate(colors.items()):
    line(40+j*183,88,65+j*183,88,c,3)
    text(73+j*183,93,m,13)
for j,(reg,title) in enumerate(zip(regimes,titles)):
    group=next(v for v in g if v["regime"]==reg)
    left=70+(j%2)*490
    top=140+(j//2)*300
    pw,ph=390,225
    X=lambda xx:left+(math.log(xx)+.7)/2.1*pw
    Y=lambda yy:top+ph-(yy+6)/17*ph
    text(left,top-15,title+" | n=64 groupes",17,font_weight="bold")
    for k in [-5,0,5,10]:
        line(left,Y(k),left+pw,Y(k))
        text(left-8,Y(k)+4,str(k),11,text_anchor="end")
    for k in [.53,1,1.75,3.6]:
        line(X(k),top,X(k),top+ph)
        text(X(k),top+ph+15,str(k),11,text_anchor="middle")
    for m,c in colors.items():
        pts=sorted(zip(group["axis"],group["predictions"][m]))
        for a,b in zip(pts,pts[1:]):
            line(X(a[0]),Y(a[1]),X(b[0]),Y(b[1]),c,2)
    for x,y in zip(group["axis"],group["response"]):
        out.append(f'<circle cx="{X(x):.2f}" cy="{Y(y):.2f}" r="4" fill="#222" stroke="white"/>')
    text(left+pw/2,top+ph+37,"k / k₀ (échelle log)",12,text_anchor="middle")
    text(left+15,top+13,"ln[ω²(k)/ω²(k₀)]",12)
    winner=s[reg]["winner_declared"];loss=s[reg]["loss"][winner]
    text(left+pw-4,top+30,f"MAE agrégée {winner}: {loss:.4f}",12,text_anchor="end")
out.append('</svg>')
(P/"dispersion.svg").write_text("\n".join(out)+"\n")
