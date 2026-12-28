# S82-B — Calibration géométrique indépendante et prédiction d'un flot
## Verdict

**3/7 portes préétablies passent : G2, G4 et G7. Aucune adoption scientifique.**
Les deux gains prédictifs portent sur des lois canoniques simulées qui
établissent par construction une relation entre D et le couplage.
Le contrôle du nul porte seulement sur un bruit blanc gaussien i.i.d.
La nouvelle calibration géométrique ne se transfère pas au tore ; elle
dégrade même l'estimation moyenne de D dans la réserve. La référence 4
ne passe pas le critère de transfert entre familles, même dans la
loi synthétique où elle est vraie. Les 29 champs temporels additionnels
dégradent les prévisions. H8 ne démontre pas d'avantage transférable
sur H4. Aucun changement au monolithe, aux formules théoriques, aux
critères et aux paramètres après ouverture de la réserve.

## 1. Ce qui est réellement mesuré

Le banc sépare trois acquisitions à sous-graines indépendantes :
1. Un nuage de coordonnées à support de dimension intrinsèque déclarée
   D (entiers 2, 4, 6 à l'apprentissage, 3 et 5 à la réserve, toujours
   plongé dans 12 coordonnées observées). Cube courbé et sphère au DEV ;
   ajoute le tore produit dans HELD. Quatre estimateurs directs qualifiés,
   TwoNN/LB primitifs natifs et F3 canonique unordered, sur 192, 384, 768
   points. Ces estimands locaux restent des proxys géométriques, non une
   dimension spatiale universelle. Le nombre d'axes réels, le plongement,
   les échantillons et les paramètres ne sont jamais interchangés.
2. Une série temporelle scalaire indépendante (rotation, carte tent
   à pente non dyadique, phases i.i.d., changement d'amplitude/dérive),
   mesurée sur trois préfixes de 96, 160, 256 points. Batteries F3
   qualifiées, 29 champs et métadonnées ; aucun d temporel n'est pris
   comme D du modèle. Un seul d direct choisi sur DEV par horizon,
   aucune moyenne inter-ancres. Les deux métriques F3 standardisée et
   native ne sont pas présentées comme équivalentes.
3. Une courbe u(b)>0 simulée, mesurée par un autre canal bruité
   (bruit log .025, première mesure bruitée aussi). La vérité
   génératrice D est donnée par la géométrie, jamais par ses estimations.
   Cinq lois de couplage : trois canoniques (coefficient
   dT_obs/dln b=D−r pour r=3,4,5), une forme non linéaire de référence 4
   (terme en u) et un flot déconnecté de D. Cible : pente mesurée de
   T_obs=-ln(u/u0), obtenue par régression de log-u sur log-b. Pas de
   dérivation de la cible à partir d'un estimateur. Exposant, pente
   de flot, dimension géométrique et mécanisme restent distincts.

Le modèle simulé impose les références r=3,4,5 ; les retrouver n'est pas une
découverte ni une validation expérimentale de la loi proposée par TLog.
Ici le modèle est scalaire ; il ne traite pas plusieurs couplages
couplés de renormalisation. Le test non linéaire et celui déconnecté
illustrent pourquoi on ne peut pas présumer une référence commune.

## 2. Protocole et intégrité

- 90 DEV + 90 HELD groupes indépendants. Trois préfixes par groupe et
  32 DEV null + 64 CAL null + 64 HELD null, soit 1 020 batteries F3
  avec 29 champs, et 540 évaluations multivariées de nuages × 4
  estimateurs. 212 modèles Ridge fixés sur DEV, 19 080 prédictions
  réservées ; groupes, et non fenêtres ni points, sont les unités de
  validation. Les neuf orientations mettent en parallèle trois
  horizons de série et trois intervalles de ln b ; elles ne sont
  pas neuf prévisions temporelles causales, ces deux axes sont distincts.
- Nouveaux groupes, valeurs D, rapports b et famille torique réservés.
  Aucun modèle réajusté sur HELD. Pré-DEV consigné dans PRE_DEV.sha256 ;
  pré-HELD dans PREHELD.sha256. Archive de gel privée relue à l'octet
  près avant GO, SHA256
  b53ed2dd3b5cadea765d20fec6a6120aac5abb657d3413ca9a639a880a39b28a,
  676 030 octets, 11 entrées. Pas besoin d'accéder à la sauvegarde
  privée pour le rejeu public.
- Les 29 valeurs, leur catégorie, leur estimand et leurs supports sont
  conservés. Toutes les familles du registre courant sont utilisées
  (23 valeurs distinctes de shared_source F3, dont certaines sont
  des sous-familles spécifiques à ce moteur ; le texte pré-DEV avait
  mentionné l'ancien nombre de 19, mais la règle de sélection de
  toutes les familles n'a pas changé). La régression Ridge ne fabrique
  aucune dimension moyenne ; les prédicteurs hétérogènes sont des
  caractéristiques descriptives, standardisées par le seul DEV.
  Valeurs manquantes : masques et imputation de prédiction conditionnelle
  au DEV ; aucun zéro de dimension n'est inventé. Les calculs complets
  sont disponibles dans les résultats gzip.
- C7 calibre les maxima par groupes, tous champs numériques robustement
  standardisés sur DEV nul, CAL nul indépendant, strict rang Monte Carlo
  plus un. C8 qualifie disponibilité, support et type, non la validité
  physique. Les H4 et H8 sont deux représentations descriptives, pas
  deux modèles causaux ; les simples signaux sont présents dans le
  comparateur afin de ne pas donner artificiellement à H8 un budget
  supérieur. La qualification et le rang ne sont pas des dimensions.
- Test G1–G6 : bootstrap apparié 5 000, signes aléatoires 9 999 et Holm
  sur six p-valeurs ; le septième critère est séparé, contrôle binomial
  de Wilson (pas de p-value de permutation). Les portes nécessitent
  les marges préfixées, l'IC positif, le test corrigé et le transfert
  requis, voir PROTOCOL.md. Toutes les ablations, paires et neuf
  orientations exploratoires sont rapportées, sans promotion de la
  meilleure cellule post-réserve.

## 3. Géométrie et calibrage du flot

| Horizon | Estimateur choisi sur DEV | MAE D brute | MAE D calibrée DEV |
|---|---|---:|---:|
| Micro | F3 Levina–Bickel | 0,46927 | 0,56428 |
| Méso | natif Levina–Bickel | 0,33706 | 0,40067 |
| Macro | natif Levina–Bickel | 0,26121 | 0,32823 |

La calibration à une droite positive D~d mesure un biais fini dans les
géométries DEV, mais le biais se déplace à la réserve. Au macro, la
dégradation moyenne de 0,06702 est de 0,18490 dans le tore nouveau, et
0,00809 sur les géométries déjà connues. Plus de points améliorent la
mesure brute dans ce banc ; le calibrage ne garantit pas une amélioration.

Les références ajustées sur DEV avec D externe valent 3,00185,
4,00279, 4,99496 pour les trois lois canoniques, 3,75051 pour la forme
non linéaire r4 et 4,52056 pour le flot volontairement déconnecté.
Ces chiffres ne font pas du dernier une référence physique : dans
ce dernier cas, D ne détermine pas le flot. Même un ajustement numérique
stable peut donc produire une référence apparente sans réalité de
mécanisme.

| Loi HELD | r=2 | r=3 | r=4 | r=5 | r=8 | r libre DEV | moyenne DEV | oracle D connu+r libre |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Canonique 3 | 1,3298 | 0,4184 | 0,8322 | 1,6702 | 4,6702 | 0,4178 | 1,0002 | 0,0141 |
| Canonique 4 | 2,2876 | 1,2876 | 0,3705 | 0,7988 | 3,7124 | 0,3695 | 1,0032 | 0,0127 |
| Canonique 5 | 3,2591 | 2,2591 | 1,2591 | 0,3845 | 2,7409 | 0,3861 | 0,9946 | 0,0147 |
| Non linéaire 4 | 2,1369 | 1,1369 | 0,4131 | 1,0005 | 3,8631 | 0,4543 | 0,8943 | 0,1260 |
| Découplé | 2,7957 | 2,4155 | 2,1807 | 2,0073 | 3,5753 | 2,0650 | 1,3873 | 1,8318 |

MAE de pente globale en réserve, horizon géométrique méso, modèles
dimensionnels évalués sur la même acquisition directe calibrée.
Comparateur famille-moyenne est appris sans mesure de D. Oracle D externe
indique la limite du bruit/modèle, non instrument disponible dans un
domaine inconnu. La référence 4 est meilleure que r5 en agrégé dans le
canonique4 construit, mais moins bonne sur le tore nouveau ; voilà la limite de
transfert du d utilisé, même lorsque la vérité r4 est stipulée.

Les changements de budget seuls retournent le signe d−r dans certains
groupes (micro→macro) ; pour r=4, F3 LB 1/90 retournement, les trois autres
zéro dans ce banc. Pour r=3, les changements sont 8/90 F3 LB,
22/90 F3 TwoNN, 8/90 native LB, 19/90 native TwoNN. Cela constate un
effet d'observation, jamais une transition physique. Les cellules r2/3/4/5/8
complètes sont dans le JSON.

## 4. Les 29 champs et les familles

| Prévision du flot global (Ridge, méso) | MAE |
|---|---:|
| Comparateur simple + famille déclarée | 0,91478 |
| + D géométrique estimé, calibré DEV | **0,72716** |
| + 29 champs temporels | 0,89057 |
| H4 : quatre classes, tous champs | 0,89057 |
| H8 : six axes et deux qualifications | 0,85435 |

Le gain de H8 sur H4 est seulement 0,03622, IC95 [−0,01008; 0,08519],
Holm 0,2013, négatif sur le tore nouveau (−0,03095). Il ne satisfait
pas la porte. La totalité des 29 champs se détériore par rapport à
la géométrie seule de 0,16341, et les neuf orientations montrent
toutes une détérioration (−0,144 à −0,187). Aucune inférence de
causalité. Les 13 ajouts individuels localement favorables et les
21 retraits localement favorables sont des résultats descriptifs,
non des décisions indépendantes : voir field_add_retract.csv et
family_add_retract_pairs.csv pour les 29 champs individuellement,
H4, H8, 23 familles logicielles et paires. Les gains d'ajout les
plus élevés sont inférieurs à 0,008 sur l'échantillon ; les
transformations algébriques SpectralBeta et SpectralDimensionBruteInfo
ont exactement le même gain à l'arrondi près, pas deux preuves distinctes.

C1 saturation-rugosité de H4, C2 criticité et C3 divergence comme
classes d'instruments historiques restent inchangées ; H8 est une
cartographie séparée. C1 confinement ne dispose ici que de mesures
descriptives de retour/déplacement sur un flux observé (pas de preuve
du confinement global); C3 transition et C4 ralentissement utilisent
des résumés effectifs, mais aucun diagnostic physique n'est autorisé.
C6 Lyapunov est un proxy qualifié, non exposant certifié. Les résultats
de C7 distinguent un nul gaussien particulier. L'inventaire
held_inventory.json conserve toutes les absences et toute catégorie,
notamment la dimension spectrale non estimable dans presque toutes
les fenêtres (et non remplacée par une dimension physique artificielle).
Le schéma H8 ne crée pas de mesure supplémentaire de D.

## 5. Portes préenregistrées

| Porte | Cible | Gain | IC95 | Holm | Décision |
|---|---|---:|---|---:|---|
| G1 | Calibrer D macro vs brut | −0,06702 | [−0,10033;−0,03283] | 1,0000 | Échec |
| G2 | Flot canonique, géométrie + référence libre vs moyenne | +0,60823 | [0,47970;0,72435] | 0,0006 | Réussite conditionnelle |
| G3 | Référence 4 vs alternative fixe r5 sur canonique4 | +0,42835 | [0,10464;0,72647] | 0,0500 | Échec (tore −0,27832) |
| G4 | Réf. libre par interaction vs référence unique 4 | +0,42946 | [0,28101;0,56898] | 0,0006 | Réussite conditionnelle |
| G5 | Geo+29 vs geo | −0,16341 | [−0,25578;−0,07695] | 1,0000 | Échec |
| G6 | H8 vs H4 | +0,03622 | [−0,01008;0,08519] | 0,2013 | Échec |
| G7 | Nul iid, famille globale des trois horizons | 1/64 fausses alertes | Wilson supérieur 0,08334 | — | Réussite sur ce seul nul |

Couverture 100 % des groupes éligibles pour ces comparaisons, non
pour toutes les dimensions individuelles. Les tests de transfert
nécessitent des résultats positifs en famille connue et nouvelle ;
le verdict ne se réduit pas à la significativité pooled.

## 6. Interprétation et suite scientifique

La mesure complémentaire de dimension géométrique porte de
l'information sur le flot *si* l'interaction est construite pour
relier les deux. Elle ne la porte pas dans le mécanisme déconnecté (réf.
libre MAE 2,065 contre moyenne 1,387). L'abstention doit donc porter
sur la validité et l'identifiabilité du mécanisme, pas seulement sur
les entrées numériques. Calibrer librement r ne résout pas par magie
c, D et d_c inconnus. Garder la formule originale et la nouvelle
calibration comme voie expérimentale conditionnelle séparée. Une
future intégration ne devrait pas généraliser aux géométries et
dynamiques nouvelles à partir d'un succès de calibration sur
données synthétiques, ni définir D avec une moyenne des 29 champs.
Ce banc utilise des variétés lisses de dimension entière ; il ne
valide ni estimands multifractaux ni dimensions physiques spatiales
non mesurées. Étendre à des observables réellement indépendantes,
qualifier les métrique/samples/déformations et tester les relations
inverses avec plusieurs étalons physiques. Les résultats négatifs
restent conservés intégralement.

## 7. Fichiers et rejeu

- PROTOCOL.md, PRE_DEV.sha256, PREHELD.sha256 ; le script run.py et
  audit.py gelés avant la réserve. La figure synthétique est descriptive.
- DEV, HELD, inventaires, modèle, nulls et toutes prédictions dans
  les dossiers dev/ et held/ ; les champs typés sont inclus dans les
  groupes gzip avec support et statut. Les CSV offrent une lecture
  directe. S82_B_summary_compact.json synthétise les seules statistiques.
- audit.py, audit.log : **61 826 assertions**, recalcul des pentes,
  références, estimations calibrées, rangs, 19 080 produits prédictifs,
  pertes et décisions, erreur maximale 3,997e−15. Pas de calcul
  d'estimateur substitué dans l'audit : les rejeux natifs contrôlent
  cette partie séparément.
- V3.2.7 candidate intacte, SHA256
  c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7.
  Le fichier public exact est téléchargeable à :
  https://github.com/FindPrint/TLog-Research-Archive/releases/download/s81-conditional-contract-visual-human-audit/TLog_V3_2_7_Universel_Candidate.py
  Aucun fichier humain ni données tierces, toutes synthétiques. Le moteur
  n'est pas dupliqué dans cette archive de recherche.

Dans un dossier isolé, après extraction et vérification de
MANIFEST.sha256, obtenir le monolithe exact ci-dessus (ou disposer
du fichier déjà délivré), puis :
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum -c PRE_DEV.sha256
sha256sum -c PREHELD.sha256
python run.py replay-dev --mono /chemin/TLog_V3_2_7_Universel_Candidate.py --out replay_dev
python run.py replay-held --mono /chemin/TLog_V3_2_7_Universel_Candidate.py --fit dev/fit.json --out replay_held
for f in dev/* held/*; do cmp "$f" "replay_$f"; done
python audit.py
python plot.py
```
La figure requiert Matplotlib ; les calculs du banc nécessitent
NumPy et SciPy. L'environnement est documenté.

Les 5 fichiers DEV et 6 fichiers HELD sont identiques à l’octet dans
deux exécutions (originale et rejeu), voir replay_summary.json.
Les archives et le manifeste ont été relus avec CRC et SHA-256.

