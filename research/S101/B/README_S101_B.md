# S101-B — État apparié et réponse physique à un champ
## Conclusion primaire (R0)
Les 80 chaînes de pilotage encadrent la cible ξ/L=0,65 dans les 8 cellules. Cette interpolation ne garantit pas l'appariement confirmatoire. Après scellement, 96 nouvelles chaînes indépendantes ont été calculées (147 456 observations), soit 176 chaînes et 188 416 observations avec les pilotes. Le simulateur en champ positif utilise le refus par spin fantôme fixé, vérifié sur quatre petits systèmes par énumération des configurations : 12/12 comparaisons E,m,m² satisfont le seuil grossier 4 erreurs standard + 0,005 (24 chaînes d'audit de 8192 observations). Le H de liens rapporté exclut explicitement −hM. Les graines des deux tests D2 sont couplées entre β pour l'audit logiciel, sans prétention de réplications physiques indépendantes ; toutes les graines des 176 trajectoires primaires sont distinctes.
La comparaison combine deux bras indépendants: χ_fluct=βN⟨m²⟩ à h=0 ; réponse finie R_h=⟨m(h)⟩/h à h>0, h fixé depuis m² pilote, βhN√m²_pilote=0,8. Il ne s'agit pas d'une dérivée infinitésimale. Les seules unités du champ sont celles explicitement déclarées par H−hM. Les observations Wolff ne sont pas du temps physique.
7/8 cellules passent le gate (IC95 de q entier dans [.55,.75], ESS≥30, Rhat≤1,1, bootstrap valide et réponse positive). La cellule D5 L7 échoue q≈.5404 IC [.5293,.5524], ESS min 8.13, Rhat 1.115; elle est conservée, ratio descriptif non qualifié. Les IC par chaîne regroupée ont seulement 6 chaînes par bras et ne sont pas corrigés pour multiplicité. 
| D | L | q = ξ/L | R_h/χ_fluct | IC95 ratio | état |
|---:|---:|---:|---:|---:|---|
|2|12|.6382|.8765|[.8550,.8992]|qualifié|
|2|20|.6338|.8623|[.8351,.8892]|qualifié|
|3|8|.6435|.8746|[.8404,.9103]|qualifié|
|3|12|.6075|.9065|[.8849,.9244]|qualifié|
|4|6|.6529|.9020|[.8775,.9260]|qualifié|
|4|9|.6417|.8924|[.8787,.9086]|qualifié|
|5|5|.6559|.9086|[.8798,.9394]|qualifié|
|5|7|.5404|1.4311|[.9728,1.9749]|REFUSÉ|
D4 : g4 passe de 6.6409 à 6.4464, réponse indépendante R_h de 12.3125 à 27.4580, pourtant (D−4)ln(L/L0)=0. Les deux réponses finies normalisées sont proches, compatibles avec une non-linéarité de champ de même ordre. Les sept ratios qualifiés sont inférieurs à 1, compatible qualitativement avec saturation de la réponse au champ fini; cela n'identifie ni la référence 4 ni une nouvelle physique. La différence de g4 peut être due au Binder U et au q (g4=3U/q^D) ; q n'est pas une constante exacte. Demeurent deux tailles par dimension dans R0 : insuffisant pour séparer duelles fonctions de taille. L'appariement tolère des différences réelles de q : ni identité des états, ni égalité d'Hamiltoniens, ni même classe d'universalité. 
Audit indépendant : 48 mesures reconstituées des données brutes jusqu'à 1e−12 ; intégrité, cardinalités, graines, congruence des spins et gates vérifiées ; cinq rejeux sentinelles à l'octet. L'extension D4 est séparée: tailles complémentaires préspecifiées après génération de R0, jamais utilisées pour retuner R0.
## Rejeu
```sh
g++ -O3 -std=c++17 -o ising ising.cpp
python exact.py
python run.py plan
python run.py pilot
sha256sum -c CONFIRM_FREEZE.sha256
python run.py DEV
python run.py HELD
python run.py analyze
python summary.py
python audit.py
python run.py replay
```
Les scripts reprennent les CSV existants, n'écrasent pas les chaînes complètes. Pour une reproduction complète, copier les sources dans un dossier neuf. La preuve par petits systèmes n'établit pas l'équilibration à toutes tailles. Aucune donnée personnelle/naturelle ni théorie/monolithe modifiée.

## Extension distincte S101-BX (D4 L7/L12)
Gel distinct, même cible, 20 pilotes indépendants et 24 chaînes confirmatoires; 44 chaînes, 47 104 observations. Les deux pilotes encadrent la cible. L7 CAL : q=.65507 [.64370,.66486], ESS minimale 318.96, ratio réponse/χ=.89171 [.85329,.93498], g4=6.38059 ; qualifié. L12 HELD : q=.68752 [.67566,.69992] satisfait bien l'appariement, mais ESS minimale=7.81 et Rhat=1.13773 violent le gate. Ratio 1.11712 [.85304,1.40014], g4=4.99627 et réponse 68.9412 restent uniquement descriptifs. Ne pas remplacer L9 par cette cellule refusée ou la réintégrer à un ajustement. Appariement q n'est pas équilibration de la réponse h. 
Total R0+BX : 220 chaînes (100 pilotes, 120 confirmation, hors 24 chaînes d'audit indépendant), 235 520 observations de production, 8/10 cellules qualifiées. 60 mesures physiques recalculées indépendamment, 7 trajectoires de rejeu exact (5+2). Avec l'échec L12, le duel de lois de taille n'est toujours pas confirmable sur les grandes tailles. Une prochaine campagne devra allonger la durée ou améliorer le mélange au champ, avec un budget préfixé et sans réutiliser ces graines. 
Pour rejouer BX dans extension_D4 : même compilation et commandes que R0 en remplaçant DEV par CAL; ne pas relancer exact.py (le noyau est byte-identique). Les contrôles principaux et extension sont archivés séparément à l'intérieur de ce ZIP.
