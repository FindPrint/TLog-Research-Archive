# S136-A — Dimension variable : quelle mesure manque-t-il ?

**Conclusion :** la dimension peut varier d'une échelle à l'autre dans une question définie. Mais une observation, un biais de repère et le changement géométrique vrai peuvent rester exactement indiscernables. Une acquisition utile dépend donc de la question : retrouver la trajectoire de dimension, qualifier sa variation, ou mesurer directement une tension physique conditionnelle. Il ne faut pas imposer D ni choisir une référence après coup.

Aucune donnée physique, aucun changement de monolithe. V3.6.7 SHA256 37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75 relu et inchangé. Cette construction de régions admissibles ne nécessite pas d'appel moteur.

## 1. Dimension effective variable et intégrale : ne pas confondre le total et la trajectoire

Déclarer l'estimand, le support et la coordonnée d'échelle ℓ=ln(b). D(ℓ) désigne ici une grandeur géométrique comparée dans **une même question** et un même type d'observation; elle n'est pas automatiquement la dimension topologique D d'un espace, la dimension m de Takens ni une entropie. Une autre question ou un autre contexte exige ses propres grandeurs et relations déclarées. Un changement avec l'échelle ne prouve pas une évolution temporelle.

Pour D(ℓ),R(ℓ) intégrables, la tension de chemin est T=∫(D−R)dℓ. Si D et R sont constants sur segments j de longueur L_j>0, elle est exactement Σ_j L_j(D_j−R_j). Avec référence fixe r et t=ΣL_j :

**T_r=t( D̄_L−r)**, D̄_L=ΣL_jD_j/t.

Le profil sur r=1…10 garde seulement l'intégrale de D; les différences entre T_r sont prévisibles à partir de t. Pour n segments il perd n−1 directions de variation de D (n=3, deux dimensions ici). La moyenne pondérée dans cette identité est imposée par l'intégrale; ce n'est pas une moyenne de différents estimateurs ou estimands. Le profil local (D_j−r) et les intégrales partielles ont d'autres informations. Si ℓ est la taille d'observation plutôt qu'un rapport d'échelles physique, cette interprétation reste descriptive.

Contre-exemple exact pour trois segments L=(1,2,1) : D=(4,4,4) ou (3,4,5) donnent identiquement toutes les tensions T_R1…R10. À r=4, la première trajectoire a trois zéros locaux, la seconde signes −,0,+. Le zéro total ne certifie ni marginalité locale ni transition. On peut même construire deux fonctions non constantes à moyenne identique, insérant une excursion positive de petite largeur compensée par une variation négative, si aucune régularité/sup de D n'est déclaré. Une intégrale finie ne permet pas de borner toutes les excursions intra-segment sans hypothèses supplémentaires. Le modèle pièce-constante de ce banc est une hypothèse, non reconstruction de trajet.

Pour q1 et p4, sous condition que la même dispersion a_j et même estimand D_j soient qualifiés dans les deux domaines, R_ret,j=2a_j−β_j et R_RG,j=2a_j. À l'échelle totale seuls Σ L_jD_j, ΣL_ja_j, ΣL_jβ_j déterminent T_ret et T_RG. L'égalité numérique de deux références ne vaut pas égalité de mécanisme. Si a statique et dynamique diffèrent, les traiter deux fois séparément. Les dix références fixes restent diagnostics; les références conditionnelles ne remplacent pas la formule originale R4.

## 2. Non-identifiabilité de la géométrie et du repère

La mesure simulée Z_j=D_j+B_j, avec erreur instrumentale bornée, contient un biais B_j de repère indépendant à qualifier. Pour tout vecteur h admissible, D' = D+h, B'=B−h produit exactement le même Z. Si B est connu commun à toutes échelles, les contrastes D_i−D_j sont identifiables par différences de Z, mais le niveau reste inconnu; si B varie, ces contrastes ne sont même plus identifiables. Une calibration indépendante du repère en moyenne pondérée identifie le niveau total, pas tous les biais locaux.

Deux mondes appariés ayant la même loi d'observation et des réponses différentes à une question donnent un taux minimal de classification forcée de 1/2 sur un choix équilibré dans cette paire : puisque la loi observée est commune, la probabilité de choisir l'une des deux étiquettes est la même sous les deux hypothèses. Cela ne dépend pas du classifieur ni du nombre de répétitions indépendantes de la même lecture; celles-ci peuvent réduire bruit mais non un alias structurel. L'abstention conserve la vérité possible sans prétendre attribuer le mécanisme. L'observation manquante (repère, contraste, dispersion ou poids) est une information opérationnelle sur la question à mesurer, pas une permission d'en deviner la réponse.

### Information algébrique et région d'incertitude

Pour x∈R^n non restreint et observation linéaire Mx, une cible cᵀx est identifiable avec une fonction quelconque de Mx **ssi c appartient à rowspan(M)**. Suffisance : c=Mᵀg implique cᵀx=gᵀMx. Nécessité : si c n'appartient pas à rowspan(M), sa projection dans ker M est non nulle; choisir h dans ce noyau avec cᵀh≠0 donne le même Mx et une autre cible. Si le nombre de nouvelles lectures scalaires est k, leur adjonction peut diminuer le défaut de rang
rank([M;C])−rank(M)
d'au plus k pour une famille de cibles C. Ce défaut est une borne inférieure du nombre de nouvelles directions indépendantes nécessaires à leur identification exacte. Dans un catalogue restreint d'actions, elle peut ne pas être atteignable. Les répétitions d'une ligne n'ont aucun gain de rang mais réduisent potentiellement l'intervalle de bruit.

L'espace réel borné peut lever certaines ambiguïtés même hors row-span. Sous contraintes x∈K et mesures intervalles, la région commune est K∩{l≤Mx≤u}; toute nouvelle observation compatible est une intersection, qui ne peut accroître la région ni les largeurs de projection. L'intervalle optimal de chaque cible linéaire est le min/max sur ce polytope. Région vide : contrat ou mesures incompatibles, pas absence physique de mécanisme. Dans le modèle ci-dessous les programmes linéaires sont calculés numériquement (tolérance 10⁻⁸ et contrôle indépendant), pas avec arithmétique d'intervalles dirigés; la formulation du certificat est exacte, pas un engagement de garantie au dernier bit pour un système de production.

Pour détecter une variation, définir V(x)=max_i D_i−min_i D_i. Le maximum admissible est le maximum des maxima des six contrastes ordonnés, et le minimum est le programme linéaire en variable t auxiliaire avec t≥D_i−D_j pour toutes paires. Si V_min>δ on rejette la constance à résolution δ; si V_max≤δ on certifie proximité de fixe, sinon **ambiguïté**. Si V_min=0, un D fixe est compatible, mais il peut coexister avec une vraie variation. La preuve du seuil utilise le support de mesure; un contrat biaisé peut étiqueter à tort.

## 3. Quelle mesure ajouter ou retirer ?

Le catalogue exact a 12 variables (D1..3,B1..3,a1..3,β1..3), baseline Z1..3 plus moyennes pondérées Abar,Betabar. Le rang baseline=5 et aucune cible exacte parmi les cibles choisies n'est identifiable. Les familles sont corrélées, pas 14 informations indépendantes.

| Question | Défaut de rang minimal, lectures indépendantes |
|---|---:|
| Niveau et tensions totales (3 cibles) | 1 |
| Variation (2 contrastes) | 2 |
| Géométries locales (3 D_j) | 3 |
| Tensions physiques locales (3 RET + 3 RG) | 5 |
| Toutes les cibles | 7 |

Les 1 562 ensembles du catalogue de 21 actions à budget 0..3 sont énumérés exactement. Au budget3, on peut identifier les 3 cibles totales (221 ensembles maximaux), les 2 différences de variation (67), les 3 D locaux (55) ou au plus 3 tensions physiques locales (10), **mais jamais les six tensions locales avec trois lectures supplémentaires** ; il faut au moins cinq directions indépendantes pour cette famille. Par exemple RET1,RET2,RET3 donne les trois RET locales, le Dbar et les tensions totales grâce à Abar,Betabar, mais ne décompose pas D_j local et R_j séparément.

Bbar, le marqueur de biais pondéré, suffit à débloquer Dbar et les deux tensions totales. Bbar plus D1−D2 et D1−D3 débloque également les trois D locaux. En retirant Bbar dans ce dernier plan, on perd les trois niveaux et intégrales, mais on conserve les deux contrastes : justifier la conservation ou l'ajout d'un repère selon la cible. En retirant un contraste, on perd l'identification de cette direction et des niveaux individuels. Une répétition d'une ligne Z ne change aucune cible exactement identifiable; les gains éventuels de bruit restent. Le plan algébrique RANK_POLICY choisit Bbar,B1,B2, qui rend identifiables les mêmes huit cibles que le plan contraste ou D locaux. Le score de nombre de cibles identifiées peut compter plusieurs intégrales dépendantes comme plusieurs questions; **il n'est pas un gain d'information indépendant ni un optimum global en politique**. Le défaut de rang complète ce score.

## 4. Banc prospectif

24 groupes HELD, 12 groupes stress, chacun quatre mondes appariés F,V,B,T, graines disjointes. 96 mondes HELD, 48 stress, 8 politiques à 3 acquisitions supplémentaires, 1 152 décisions. Tous coûtent trois lectures synthétiques en plus de cinq lectures baseline. Une lecture de contraste direct est ici une acquisition idéale déclarée; son coût réel de matériel/intervention ou planification n'est pas mesuré. Le plan ne lit jamais les latents pour sélectionner ses actions. Aucune vraie série physique.

- F : D fixe, B=0; V : D=d0+(v,0,−v), B=−(v,0,−v), dispersion variable à moyenne identique; mêmes Z, Abar, Betabar que F **à l'octet**.
- B : D fixe, B=(v,0,−v); T : D variable comme V, B=0, dispersion fixe; observations baseline identiques à B.
- Les erreurs de baseline sont appariées pour construire ces témoins; mesures supplémentaires ont bruit indépendant uniforme ±.04. Les groupes, non les mondes appariés, sont les unités indépendantes. Les trois segments sont des échelles nommées, pas une chronologie.
- Stress : B1 est décalé hors régime nominal, et marqueurs B défectueux de +.25. On ne suppose plus le contrat valide.

HELD : 96/96 vérités retenues par chacune des huit politiques, aucun signe grille/physique erroné et aucune fausse certification de variation sur ce banc borné bien spécifié. Le choix d'acquisition change toutefois beaucoup les conclusions disponibles :

| Plan, 3 lectures | Variable certifié /48 | Proche fixe certifié /48 | Ambigu /96 | Largeur D local moyenne |
|---|---:|---:|---:|---:|
| FIX_REPEAT Z1,Z2,Z3 |0|0|96|2.053|
| FIX_AGG Bbar,D2,Zrep2 |0|0|96|1.413|
| FIX_LOCAL D1,D2,D3 |48|7|41|.080|
| FIX_CONTRAST Bbar,D12,D13 |48|17|31|.233|
| FIX_TRANSPORT A1,A2,Beta1 |0|0|96|2.080|
| FIX_RET RET1,RET2,RET3 |0|0|96|2.080|
| FIX_MIX D1,D3,A1 |48|0|48|.747|
| RANK_POLICY Bbar,B1,B2 |48|0|48|.318|

Les contrastes directs ont meilleure résolution pour la question variation, malgré niveaux moins précis; les trois D directs qualifient mieux les niveaux. Deux plans au même rang peuvent donc avoir une utilité très différente à bruit fini. Ajouter uniquement des mesures de a/β réduit certains intervalles physiques locaux, mais ne donne aucun D exact ni verdict de variation dans ce banc. Répéter le signal biaisé ne lève pas l'alias.

Pour les tensions **physiques conditionnelles** (excluant le trivial signe positif de Dbar ou D_j), nombres de signes corrects certifiés :
- FIX_RET : 177/192 tensions totales, 272/288 RET locales, 34/288 RG locales; aucune variation certifiée.
- FIX_LOCAL : 135/192 totales, zéro locale; 3 792/3 840 signes diagnostiques de grille R1–10.
- FIX_CONTRAST ou RANK_POLICY : 106/192 totales, zéro locale.
- FIX_MIX : zéro totale, 12/288 RET locales,80/288 RG locales.
- FIX_REPEAT et FIX_TRANSPORT : zéro totale et locale certifiée dans HELD.

La meilleure acquisition dépend donc de la question. Même une mesure directe des tensions locales ne justifie pas une conclusion sur D variable. Les diagnostics de grille liés à un D donné ne sont pas 3 840 preuves indépendantes; ils sont des projections de régions communes.

### Stress caché : une acquisition peut tromper le contrat

Pour FIX_AGG, 24/48 certifications de variation fausses et 68 signes de grille erronés malgré région faisable partout. FIX_RET a 11 fausses variations/48; ses réponses RET directes restent correctes, mais le contrat complet ne qualifie plus le vrai état dans 12/48 et l'inférence de D devient dangereuse. RANK_POLICY produit 26/48 régions vides (refus), parmi les 22 régions faisables aucune vraie région latente retenue et 33 faux signes grille. FIX_CONTRAST donne 12 refus, 36 faisables mais aucune vérité retenue (repère biaisé) et 63 signes de grille erronés, tout en conservant la bonne réponse de variation ici. FIX_LOCAL et FIX_MIX, géométrie indépendante sans marqueurs défectueux, donnent 12 refus et 36/36 vérités retenues parmi faisables, zéro faux signe. Le biais caché n'est pas toujours détecté : la qualification ne peut pas reposer seulement sur compatibilité mathématique. Un refus est une indication de conflit à explorer; il ne confirme pas quel capteur est mauvais. Les mêmes politiques sont comparées sans réoptimisation sur stress.

## 5. Audit et reproduction

99 016 assertions indépendantes : toutes les 1 562 identifications par SVD indépendante en plus du calcul rationnel primaire, rangs/cibles et retrait, reconstruction des graines, 3 689 optimisations LP ciblées (bornes et amplitude de variation avec HiGHS dual), certifiés et projections conjointes, comptages. Le premier audit a signalé un ordre de dictionnaire JSON (clés triées), corrigé en relisant les observations dans l'ordre nommé; aucun calcul primaire, protocole ni réserve modifiés. Le jeu primaire est gelé avant génération.

Les sources sont autonomes (NumPy, SciPy), données synthétiques, résultat et audit/synthèse rejoués à l'octet. V3.6.7 est intacte. Rejeu :

    python run.py --output results_rejeu.json
    python audit.py --results results_rejeu.json --output audit_rejeu.json
    python summarize.py --results results_rejeu.json --summary summary_rejeu.json

Gate G1 identités exactes plus contrôle indépendant ; G2 réussie dans le simulateur nominal ; G3 comparaison par question descriptive. Pour appliquer au monde physique il faut des estimands qualifiés, une unité de changement d'échelle, un repère indépendant, une horloge si dynamique, et un contrat de transport/excitation; aucun signe universel ni D/R deviné. Cette méthode transforme l'ambiguïté en guide d'acquisition, pas en étiquette automatique.
