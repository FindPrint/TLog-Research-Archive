# S123-A — Décomposition intrinsèque, mouvement collectif et référentiel

**Résultat mathématique et numérique conditionnel.** Nous pouvons déterminer quels contrastes sont identifiables *avant* de calculer les estimateurs : la géométrie des observations et celle des repères déclarés fixent l'information accessible. La direction d'un signal ou une dérive stable ne garantit pas son origine. Ce volet n'altère pas V3.6.1 et n'établit aucun seuil 4 physique universel.

## 1. Théorème de l'observation affine

À une date donnée, soit n≥2 flux scalaires, des valeurs intrinsèques libres S_i, un mouvement commun C et une perturbation instrumentale I. Les chargements déclarés c_i et j_i peuvent différer. L'observation est

```
X_i = S_i + c_i C + j_i I
R = H (C,I)^T
```

où les lignes de H représentent des mesures de référence distinctes lorsqu'elles existent. La notation H décrit **ce qui est mesuré sous le modèle**, non une validation arbitraire d'une référence ou un niveau de confiance. L'opérateur de mesure est

```
A = [ Id_n  c  j ]
    [ 0      H   ] .
```

Les n premières lignes sont indépendantes et tout vecteur de `ker A` s'écrit, pour g=(g_C,g_I) dans `ker H`,

```
ΔS_i = −c_i g_C − j_i g_I,   ΔC=g_C,   ΔI=g_I.
```

Donc rang(A)=n+rang(H), nullité(A)=2−rang(H). Sans contrainte supplémentaire sur les S_i, augmenter n ou répéter les observations ne lève pas automatiquement l'ambiguïté : le même changement peut être choisi à chaque date, voire avec g constant ou lisse. La preuve s'obtient par substitution dans A ; elle donne toutes les solutions du noyau. Pour une cible linéaire

```
T = a·S + b C + d I
ΔT = (b−a·c)g_C + (d−a·j)g_I .
```

T est identifiable exactement si `(b−a·c,d−a·j)` appartient à l'espace ligne de H. En effet, il doit annuler tout g de ker H. Cette condition revient à T appartenant à l'espace ligne de A. Si elle échoue, une perturbation du noyau construit deux mondes avec **les mêmes observations et des valeurs différentes de T**. Cela concerne également tout prédicteur ou estimateur déterministe de ces mêmes observations ; avec deux hypothèses équiprobables strictement indistinguables, aucun classificateur n'a un risque directionnel inférieur à 1/2 sur la paire.

### Contre-exemples essentiels

* Cas c_i=j_i=1 : les différences X_i−X_j donnent S_i−S_j, mais pas S_i absolument. Par exemple (S1,S2,C,I)=(1,−1,2,3) et (0,−2,3,3) donnent X=(6,4) et même mesure I=3 ; les S absolus ne sont pas identifiés.
* Si un **repère I** fiable est acquis, X_i−j_i I identifie S_i+c_i C. Il ne sépare pas C des S_i.
* Si la référence mesure C+I et c_i=j_i=1, chaque S_i est identifiable par X_i−(C+I), même si C et I ne sont pas séparément identifiés. Deux références indépendantes au sens de rang identifient C,I et tous les S_i ; deux copies proportionnelles ne le font pas. Deux instruments distincts ne garantissent donc pas deux directions informationnelles indépendantes.
* Un contraste pur a·S est identifiable si (a·c,a·j) est dans l'espace ligne de H. En absence de référence, il faut simultanément a·c=0 et a·j=0. Pour n=4 sans repère, chargements égaux donnent un espace de contrastes de dimension 3 ; c=(1,1,1,1), j=(1,2,3,4) le réduisent à 2. La différence S_i−S_j peut même devenir inestimable alors que certains contrastes combinés d'ordre supérieur sont exacts. En général, dimension = n−(rang([H;c_i,j_i])−rang(H)). Ce résultat ne préconise pas de moyenner les flux : toute combinaison est déclarée et sa cible précise.

## 2. Intervalles exacts et alignement

Supposons deux références synchrones et indépendantes au sens du modèle de chargement, mesurant séparément C,I. Si les observations et références présentent des erreurs bornées respectivement par e_i,e_C,e_I, la cible a·S a pour centre

```
m = a·X_obs − (a·c) C_obs − (a·j) I_obs
w = Σ_i |a_i|e_i + |a·c|e_C + |a·j|e_I .
```

L'intervalle [m−w,m+w] est conservateur. Il est exact comme ensemble projeté lorsque les erreurs peuvent occuper indépendamment toute la boîte déclarée. Les extrémités sont atteintes en choisissant les signes adéquats aux sommets. Si des corrélations ou contraintes sont connues, cette boîte peut être trop large ; si la calibration ne respecte pas ses bornes, elle n'est même plus conservatrice. L'incertitude n'est pas une preuve physique ou une probabilité de couverture empirique.

Un repère z=I(t+δ)+e, |e|≤ε, ne calibre I(t) qu'en ajoutant une borne de variation temporelle |I(t+δ)−I(t)|≤L|δ|. Alors I(t)∈[z−ε−L|δ|, z+ε+L|δ|]. Sans cette hypothèse ou synchronisation, il n'existe pas de borne finie déduite de z seul. Témoin : observation X(t)=0 et référence I(t+δ)=0 avec δ>0 ; I(t)=+k et S(t)=−k ou I(t)=−k et S(t)=+k produisent exactement les mêmes données, pour tout k arbitrairement grand. La référence peut être très précise et cependant ne pas répondre à la question posée.

La porte du signe doit être stricte : m−w>0 ou m+w<0 ; si 0 est dans l'intervalle, le signe reste ambigu. Le témoin hors support de l'audit (erreur déclarée 1/8, observation 1/4, vraie dérive I=0, référence erronée z=1) donne un faux intervalle négatif [−7/8,−5/8] alors que la cible vraie vaut +1/4. **Résolution ou incertitude déclarée ne remplacent pas validité de l'étalon.**

## 3. Rotation, translation et signes

Pour des vecteurs en dimension spatiale D≥2, le modèle de repère commun est Y_i = Q(S_i+C)+I où Q est orthogonale. La soustraction à une même date donne Y_i−Y_j=Q(S_i−S_j). Les translations communes s'éliminent ; la norme de la différence est préservée sous Q ; une composante signée, en revanche, dépend de l'orientation. Avec Q(t) variable, une variation temporelle du flux dans le repère observé peut provenir du seul changement de Q. Une orientation connue et une translation I connue donnent Q^T(Y_i−I)=S_i+C ; C reste confondu avec la partie intrinsèque.

L'identification du repère linéaire orthogonal à partir de r vecteurs indépendants dont l'image est connue dépend du groupe autorisé : dans O(D), il faut r=D ; dans SO(D), r=D−1 suffit, le signe du dernier axe étant fixé par l'orientation propre. Sous ces seuils, une transformation non triviale agit dans le complément orthogonal sans modifier les références. Pour O(D), on peut réfléchir un axe manquant ; pour SO(D), on peut tourner de π dans un plan manquant. Cela suppose des correspondances exactes de vecteurs et un rang qualifié ; ce n'est pas une garantie numérique lorsque les correspondances sont presque colinéaires. L'audit construit explicitement deux mondes de même Y, mais de différence physique signée opposée, **même avec une rotation propre et non une réflexion**. Un invariant de norme ne fournit pas en lui-même la composante perdue.

## 4. Banc et contre-audit

Le protocole `PROTOCOL_S123_A_FR.md` a été figé avant exécution (SHA256 dans PROTOCOL.sha256). Les calculs utilisent des rationnels exacts. Le contrôle des rangs est double : élimination par fractions de Python et SymPy. L'audit séparé `independent_audit.py` ne réutilise aucune fonction du calcul ; il teste le rang du sous-espace à deux dimensions via déterminants, les sorties d'intervalles et les statuts.

| Groupe de tests | Résultat |
|---|---:|
| Configurations de rang n=2–5, six chargements, huit références | 192/192 |
| Cibles contrôlées avec deux méthodes d'espace ligne | 4 096/4 096 |
| Cibles non identifiables, alias explicites de même observation | 1 763/1 763 |
| Intervalles de boîte, extrema par sommets et vraie cible incluse | 1 782/1 782 |
| Intervalles de signe strictement déterminé | 1 434/1 782 |
| Références désalignées sous mouvement borné, conservation de la vérité | 48/48 |
| Faux signe par omission du décalage dans les cas à variation non nulle | 27/27 |
| Configurations r=0…D, D=2…10 | 63/63 |
| Orientation connue sous hypothèse O(D) / SO(D) | 9/63 / 18/63 |
| Assertions du calcul / audit indépendant | 16 905 / 8 512 |

Ces dénombrements correspondent à des témoins synthétiques exacts, **pas à une fréquence d'erreurs mesurée sur la nature**. Les deux replays JSON sont identiques à l'octet près (public/results.json, public/audit.json et leurs copies de rejeu). Aucune graine d'un test antérieur, aucun jeu physique réutilisé.

## 5. Implications pour C1–C10, 29 estimateurs et TLog

C7 doit qualifier la référence et le nul ; C8 doit qualifier la question (intrinsèque, collective, instrumentale), l'axe, le caractère temporel et le rang du support ; C9 peut propager une erreur bornée du repère ; C10 peut choisir une mesure complémentaire qui réduit réellement le noyau de l'observation. Ce sont des rôles candidats, pas des régimes physiques nouveaux. Si une mesure supplémentaire est la copie d'une mesure existante, elle peut réduire le bruit sous hypothèse d'erreurs indépendantes, mais elle n'augmente pas le rang d'identifiabilité par elle-même.

Conserver les flux bruts et les lectures corrigées séparément ; ne pas supprimer automatiquement un mouvement commun (il peut être physique). Étudier les 29 estimateurs sur chaque lecture, les contrastes signés et l'axe, et refuser une attribution qui tombe dans le noyau. La référence 4 n'est pas abordée par cette identité et ne peut être validée par un simple changement de repère. Le résultat est la possibilité d'un test conditionnel **falsifiable** de l'observabilité, sans changer la théorie ni imposer une moyenne.

## Reproduction

```sh
python s123_a.py /tmp/s123_a_result.json
cmp results.json /tmp/s123_a_result.json
python independent_audit.py results.json /tmp/s123_a_audit.json
cmp audit.json /tmp/s123_a_audit.json
sha256sum -c SHA256SUMS.txt
```

Python 3 et SymPy (1.14.0), sans réseau. Toutes les données sont construites dans le code. Aucune donnée source tierce.
