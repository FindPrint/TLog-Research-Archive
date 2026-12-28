# S83-A — Perturbation contrôlée, observabilité et calibration dimensionnelle

**6/7 portes préétablies réussies ; aucune validation universelle ni adoption du modèle physique.** La question posée par S82 était fondamentale : un couplage constant peut être un vrai point fixe ou une mesure gelée; l'inversion peut retourner un D plausible sans preuve que le mécanisme fonctionne. Ce banc montre ce qu'une acquisition active et une mesure étalonnée complémentaire peuvent fournir dans des conditions contrôlées **et simulées**, et ce qu'elles ne peuvent pas fournir.

## 1. Contrat de mesure

La loi originale est conservée. Pour la seule interaction scalaire conditionnelle,

\[
\frac{du}{d\ell}=c(r-D)u-au^2,\quad \ell=\ln b,\qquad T_{obs}=-\ln[u(b)/u(1)],\quad D_{dyn}=r+(\partial_\ell T_{obs}-au)/c.
\]

La calibration ajuste l'équation intégrée, sans dériver brutalement un signal bruité. D physique déclaré, d géométrique estimé et r critique sont distincts; le proxy D ici est **une deuxième observation simulée sous une métrologie définie** et non une des dimensions fractales des 29 estimateurs. Les commandes et l'axe de rapport de longueurs sont déclarés. Une commande contrôlée n'est pas supposée disponible ni applicable à tout système réel.

| Mode | Acquisition (par groupe) | Budget |
|---|---|---:|
| O | 2 répétitions de parcours, état initial inchangé | 2×6=12 |
| I | 2 parcours avec état initial ×0,65 et ×1,35 | 2×6=12 |
| OP | Répéter + 2 lectures proxy D indépendantes (remplacent 2 points de flot) | 2×5+2=12 |
| IP | Intervenir + 2 lectures proxy D indépendantes | 2×5+2=12 |

Les modes appariés représentent quatre acquisitions contrefactuelles; bruit indépendant par parcours et mode, même condition latente. Les 12 scalaires n'impliquent pas un coût équivalent en temps, énergie, argent ou niveau de contrôle physique. Les observations proxy sont payées dans ce budget; l'inversion de D_dyn n'utilise jamais le proxy, qui qualifie la concordance. Les deux dernières observations de chaque parcours sont exclues de l'inversion et servent à la qualification prospective de la courbe. Le statut global ne peut être annoncé qu'après acquisition complète.

80 groupes DEV (5 dimensions externes connues); 120 CAL indépendants (3,07 à 3,82, nominal actif/équilibre); 900 HELD (9 familles×100, nouvelles dimensions, nouvelles échelles) ; 32 paires témoins exacts d'alias, hors gates primaires. Les 3 600 prédictions de quatre modes ne sont pas des réplications indépendantes. Les équations génératrices (DOP853, en log u) sont indépendantes de la formule fermée du fit. Les groupes bruts, mesures, prédictions, seuils, états et décisions sont intégralement archivés.

Protocole et script pré-DEV gelés dans `PRE_DEV.sha256`; fit, CAL et bootstrap dans `PRE_HELD.sha256`. Sauvegarde privée de l'archive de gel S83_A_PREHELD.zip, SHA-256 `9f56423e6bf50208ec41db42707271e871fc6aead4c42a5adb66d522eb72924a`, 252 569 octets, relue intégralement à l'octet près avant lancement HELD. Aucun seuil, générateur ou fit modifié ensuite.

## 2. Calibration nominale et qualification

| Paramètre | Vérité générateur | Fit DEV | IC95 : 199 rééchantillonnages bootstrap de groupes (stratifiés D) |
|---|---:|---:|---|
| c | 0,8 | .799406 | [.796011,.802161] |
| r | 4 | 3.997946 | [3.992562,4.003322] |
| a | .55 | .547674 | [.543122,.552466] |

199/199 fits bootstrap valides ; condition Jacobien 4,23. Il s'agit d'une récupération de paramètres d'une équation connue par construction, pas d'une estimation universelle de 4.

Seuil CAL global (95% rang) par mode : O=10,180741 ; I=.992306 ; OP=13,026380 ; IP=1,189553. Quatre diagnostics nommés (résidu de suffixe, ratio d'ancres, insuffisance d'excitation, écart au proxy s'il existe) sont combinés par maximum, puis calibrés sur les groupes nominales CAL avant consultation HELD. L'observation non excitée ne peut pas discriminer, et son seuil global est large; ce comportement explique notamment pourquoi OP ne refuse pas tous les biais du flot malgré son proxy. Ces seuils ne sont pas destinés aux données de terrain sans requalification et ne doivent pas être réajustés à partir des échecs réservés.

| Groupe nominal | Mode | Admis/100 | MAE D tous groupes | MAE D admis | Couverture intervalle D CAL | MAE weak linéaire |
|---|---|---:|---:|---:|---:|---:|
| Équilibre | O | 93 | .016721 | .016739 | .96 | .625398 |
| Équilibre | I | **95** | .015465 | .015089 | .93 | .614314 |
| Équilibre | OP | 97 | .017906 | .017763 | .95 | .628773 |
| Équilibre | IP | **97** | .017046 | .016306 | .96 | .613416 |
| Actif | O | 100 | .016994 | .016994 | .95 | .607338 |
| Actif | I | **95** | .016529 | .015029 | .91 | .599276 |
| Actif | OP | 100 | .017714 | .017714 | .92 | .606679 |
| Actif | IP | **95** | .019020 | .017976 | .98 | .596481 |

Le comparateur faible omet le terme nonlinear a u et produit ici un biais marqué. Le proxy direct OP/IP nominal a MAE .02656 à .03548 ; il n'est pas fusionné avec la dimension du flot. Les intervalles d'inversion sont calibrés sur CAL nominal ; des pics de précision dans ces familles ne certifient pas les mécanismes extérieurs. Sur le véritable équilibre non perturbé, prédire une constante est même légèrement meilleur pour les suffixes O (.012777 contre .015473 MAE log), alors que l'intervention a un effet sur le flot : I .015365 contre .185672 pour la constante. Une prédiction excellente d'un signal stationnaire ne prouve pas le mécanisme.

## 3. Les résultats décisifs (nouvelles réserves)

![Synthèse des quatre modes](intervention.svg)

Nombre de faux accords statistiques admis sur 100 (plus petit = meilleur). Les cas hors contrat sont **non admissibles physiquement** quel que soit le test; la colonne mesure ce qu'un test aveugle aux étiquettes laisse passer.

| Témoin hors modèle | O | I | OP | IP |
|---|---:|---:|---:|---:|
| Capteur totalement gelé | 94 | **0** | 94 | **0** |
| Capteur répondant au reset mais sans évolution | 92 | **0** | 93 | **0** |
| Terme cubique | 94 | 2 | 95 | 10 |
| Deux couplages | 93 | 79 | 98 | **55** |
| Nouvelle interaction | 96 | 24 | 95 | **29** |
| Biais caché du flot, proxy indépendant | 89 | 78 | 93 | **0** |
| Biais commun au flot et au proxy | 93 | 89 | 95 | **87** |

- Intervention seule, rejet des deux types de gel : 100/100, contre 6/100 et 8/100 par répétition. Différences appariées .94 (IC95 [.89,.98]) et .92 ([.86,.97]), Holm .0004 chacune. La couverture nominale à l'équilibre est préservée (95/100 vs 93/100).
- Le capteur reset suit les ancres commandées : le test **ancre seule** en I admet 94/100 de ces cas; le test global I en admet 0. Gain de rejet .94 ([.89,.98], Holm .0004). Ce n'est pas seulement un détecteur de commande non exécutée.
- Biais caché uniquement dans le flot : I admet 78/100, IP 0/100 ; gain de rejet .78 ([.70,.86], Holm .0004), alors que les nominales IP gardent 97/100 et 95/100 admis. Le proxy indépendant peut donc qualifier une discordance au même budget scalaire. L'effet est celui de la combinaison intervention + référence indépendante dans ce protocole et ses seuils; ne pas attribuer le résultat à chaque facteur seul.
- **Le biais commun subsiste :** IP admet 87/100, MAE de D sur tous groupes .448648, MAE des admis .444406 (87/87 erreurs >.15), couverture de l'intervalle CAL 0/100. Le proxy est lui aussi décalé, MAE .450531, et l'accord des instruments n'infère pas leur indépendance. Les 32 paires construites avec observations, commandes et proxy identiques mais vérités D différant .45 produisent exactement les mêmes réponses dans les 4 modes (128/128). Une observation d'un flot et un proxy soumis à la même transformation ne lèvent pas la non-identifiabilité.
- Les autres mécanismes sont parfois partiellement détectables mais ne satisfont pas tous le taux de rejet préfixé. La porte universelle exige 80% de rejet de chacune des familles cubique, deux couplages, autre interaction, biais commun ; les rejets IP sont 90%, 45%, 71%, 13%. Seul le cubique passe ce sous-critère. L'inversion d'un nul gelé peut même donner une MAE D quasi nominale si sa constante a été choisie selon l'équilibre supposé; cela n'est jamais une preuve qu'il s'agit d'un flot physique.

## 4. Bilan verrouillé

| Porte | Résultat |
|---|---|
| G1 Calibration nominale de r et IC | Oui |
| G2 Erreur / couverture / admission I et IP nominales | Oui (4/4) |
| G3 Intervention vs répétition pour les deux capteurs gelés | Oui (2/2) |
| G4 Référence complémentaire indépendante contre biais du flot | Oui |
| G5 Test global vs ancre seule (capteur reset) | Oui |
| G6 Rejet hors modèle universel | **Non (1/4)** |
| G7 Contrôles, égalité des budgets, aliases et absence de fuite | Oui |

Le résultat soutient un contrat *conditionnel d'observabilité* : dans les modèles et amplitudes commandées, une intervention accroît la qualification du mécanisme et une mesure vraiment indépendante peut révéler un décalage latent. Mais une méthode agnostique doit conserver explicitement la distinction « D compatible avec ce modèle » / « D externe mesuré » / « mécanisme non établi ». Les commandes et observateurs réels demandent leur propre vérification, unités, incertitudes, restrictions temporelles et tests de biais. Le rappel mathématique est que u stationnaire équivaut à D=r−a u/c dans la forme normale, même lorsqu'un autre instrument ou mécanisme est immobile. L'inversion du scalaire ne peut certifier son hypothèse. Aucun résultat des 29 estimateurs n'est remplacé, aucun certificat physique ni causalité annoncée.

## 5. Reproduction

`run.py selftest` réussit 8/8 contrôles (alias, c/r non-identifiable à une dimension, marginalité, unités, solution indépendante, préfixe inchangé malgré suffixe arbitraire, test exact de signes et invalides). Audit indépendant : 92 220 assertions, réintégration RK45 sur u au lieu de DOP853 sur log u, 8 320 trajectoires archivées, écart max de log vérité 2,70e−9, max différence dimension inverse 5,17e−8. Recalcul des scores de qualification, saturation des bornes, CAL, intervalles, pertes, permutations normalisées et Holm. Le rapport ne revendique pas une validation de physique hors du générateur.

Rejeu dans un répertoire distinct, sans écraser les preuves :

```sh
sha256sum -c MANIFEST.sha256
python run.py selftest
python run.py dev --out replay_dev_new
python run.py held --out replay_held_new --fit replay_dev_new/fit.json --permit REMOTE_PREHELD_EXACT_READBACK_GO
python audit.py
python plot.py
```

Le token de rejeu sert à expliciter l'étape de gel ; la réserve est maintenant ouverte et il ne constitue pas une sécurité cryptographique. `REPLAY.json` contrôle la reproduction exacte des fichiers DEV/CAL/HELD. Les données sont exclusivement synthétiques, non sensibles et redistribuables.
