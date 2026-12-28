# S83-B — Le retrait de tendance ne doit pas effacer la physique

## Contrat scientifique

L'objectif est de tester une option de décomposition de signal sur une
réserve synthétique réellement séparée : le brut, une tendance estimée
uniquement sur le passé et un résidu. La tendance n'est pas un bruit par
définition. Elle peut être précisément l'observable physique recherchée.
Une projection calculée à partir du même flux ne forme pas un capteur
indépendant, et ses désaccords ne démontrent pas la causalité. Le
monolithe V3.2.7 et son registre des 29 champs restent intacts.

Pour chaque emplacement t, la droite OLS locale estime le niveau
à t sur t−32,…,t−1. L'option robuste Theil–Sen prend la médiane des
pentes de paires sur ces emplacements, puis la médiane des intercepts.
Le résidu est x_t−tendance_t. Pas de filtre centré, normalisation globale
avant décomposition, ni interpolation de trou. La tendance et le
résidu restent distincts, leurs unités et supports sont conservés.
Les préfixes sont reconstructibles exactement aux flottants près.

Les comparaisons principales utilisent les 80,144,208 emplacements
comparables après le warmup [0,32), soit les segments [32,112),
[32,176), [32,240). **Il faut distinguer nombre de valeurs comparables
et acquis total** : la décomposition utilise aussi les 32 acquisitions
précédentes, tandis que le brut principal ne les résume pas explicitement.
Un supplément pré-HELD séparé analyse donc le brut sur [0,end),
même acquisition totale que les options causales, avec 32 valeurs
de plus en entrée des estimateurs bruts. Ce contrôle de sensibilité
ne modifie aucun seuil, modèle ni critère S83-B principal. La
robustesse Theil–Sen reste un instrument expérimental de recherche.

## Vérités génératrices et données

- 108 DEV et 108 HELD groupes indépendants (9 familles et 12
  répétitions chacune), paramètres de réserve et dates changés.
  Niveau/pente/variance physiques, changement de corrélation AR
  (témoin de ralentissement), passage oscillation→carte tent/skew tent
  (dynamique contrôlée), trois perturbations instrumentales opposées
  et des nuls stationnaires. Pour niveau, pente et gain, les
  mécanismes physiques et instrumentaux homologues ont les mêmes lois
  de mesure : cela constitue une limite d'identifiabilité, pas un
  classement de phase. Aucun modèle n'utilise la famille vraie, la
  date programmée ni la série latente en entrée.
- 24 nuls DEV et 48 nuls CAL, 64 nuls HELD, tous sur mixture
  gaussienne i.i.d./AR/harmonique bruitée ; C7 max global sur 5 vues
  × 3 horizons et champs numériques qualifiés, rang fini plus un.
  Le contrôle ne s'applique qu'à ces modèles nuls. 48 CAL négatifs
  supplémentaires pour les seuils opérationnels, mélange des nuisances
  instrumentales et stationnaires, aucun groupe HELD utilisé.
- 408 modèles (344 primaires et 64 comparaisons aux huit autres
  orientations), 344 seuils opérationnels. Régression logistique
  L2 C=.3 figée, représentation robuste et masques ajustés exclusivement
  sur DEV. Les neuf orientations support/cible ne sont pas toutes des
  prévisions : cible plus tardive = prévision, diagonale = détection,
  cible passée = reconnaissance rétrospective ; l'orientation
  temporelle de l'acquisition ne change pas.
- H4 respecte le registre historique C1–C4 ; H8 est un découpage séparé,
  descriptif (axes de confinement/roughness/transition/ralentissement/
  complexité/chaos, C7/C8). Le ralentissement AR n'est pas une preuve
  de criticité physique, ni un proxy de Lyapunov une certification du
  chaos. Les composantes restent séparées, pas de d moyen.
  Les valeurs brutes, les absences, les types, unités, supports et
  dépendances algébriques F3 sont archivés. Les modèles prédictifs
  apprennent sur les caractéristiques, jamais une dimension commune.
- 24 paires alias structurelles (réplique physique et instrumentale
  à observations égales), en dehors des résultats de groupe principaux.
  Leur égalité n'est pas une nouvelle taille d'échantillon de
  validation indépendante.
- 6 contrôles structurels indépendants : tous les préfixes et leurs cinq
  vues sont inchangés à l'ajout d'un suffixe ; équivariance affine
  vérifiée ; reconstruction max 4,44e−16 ; chaque trou implique 33
  emplacements dérivés indisponibles, aucun compactage ; la batterie
  de 29 champs s'abstient en préflight sur le résidu lacunaire.
  Ces contrôles ne sont pas des tests de détection scientifique.

Les critères G1–G5 utilisent des différences Brier appariées et des
groupes indépendants: bootstrap 5 000, signe 9 999 Monte Carlo et Holm
familial. Les G6/G7 sont des critères de fonctionnement à seuil gelé et
de couverture, indépendants des tests de signe. Les résultats
d'ablations et de paires sont descriptifs, aucune sélection sur HELD.
Le protocole pré-DEV est gelé, puis le pré-HELD complet est sauvegardé
et relu dans un stockage distinct avant GO. Les mêmes scripts servent
au rejeu sans refit de la réserve.

## Résultats principaux : une seule porte, non généralisable

**1/7 critères franchis : G6, fonctionnement local à seuil calibré
sur les dérives instrumentales. Aucune adoption scientifique des
transformations ou des nouvelles représentations.** Le retrait de
tendance peut atténuer un artefact et simultanément effacer une
intervention physique réelle. Le contrôle warmup supplémentaire
renforce cette réserve.

| Méso → méso, 108 groupes | Brier | Brier pente physique déjà apparue (8 groupes) | TP/40 | FP/68 |
|---|---:|---:|---:|---:|
| Brut simple | 0,24262 | 0,22013 | 6 | 10 |
| Brut +29 | 0,20826 | 0,31881 | 12 | 7 |
| Tendance OLS +29 | 0,30014 | 0,52025 | 3 | 5 |
| Résidu OLS +29 | 0,19623 | 0,45698 | 18 | 6 |
| Tendance Theil–Sen +29 | 0,29012 | 0,40762 | 4 | 9 |
| Résidu Theil–Sen +29 | 0,21004 | 0,50059 | 16 | 7 |
| Paire OLS +29 | 0,25438 | 0,45491 | 15 | 7 |
| Paire Theil–Sen +29 | 0,25114 | 0,40950 | 13 | 8 |
| Brut + tendance et résidu robustes +29 | 0,24371 | 0,43667 | 11 | 6 |

Les TP/FP sont des décisions aux seuils propres gelés sur les
48 groupes CAL négatifs (ordre statistique 45/48, strict >).
Les seuils ne sont pas des probabilités de changement physique
universelles. Pour G6, le faux positif sur INST_trend déjà apparue
passe de 1/8 à 0/8, soit 12,5 points ; la détection physique de
12/40 à 16/40 (30 à 40 %). La FPR robuste négative globale reste
7/68 soit 10,29 %, Wilson95 supérieur 19,76 %, très près de la
limite préfixée de 20 %. Les 8 témoins du sous-groupe instrumental
restent peu nombreux. G6 ne mesure pas la précision de la distinction
dans tous les mécanismes, ni un gain global de prédiction Brier.

Le résidu OLS marque localement un meilleur Brier agrégé que le brut
(0,19623 contre 0,20826), mais cette cellule n'est pas une porte
confirmatoire OLS résidu vs brut ; et le sous-groupe de pente physique
se détériore. Dans l'option robuste résiduelle, la détérioration sur
pente physique est nette dans ce banc (0,31881 → 0,50059).
La paire robuste conserve formellement la tendance mais ne restaure
pas automatiquement la puissance ou le Brier.

| Porte | Différence Brier brut/comparateur − candidat | IC95 | Holm p | Décision |
|---|---:|---|---:|---|
| G1 Brut+29 vs simple | +0,03435 | [−0,01709;0,08304] | 0,4395 | Échec |
| G2 Résidu robuste vs brut | −0,00178 | [−0,05953;0,05664] | 1,0000 | Échec |
| G3 Paire vs résidu robuste, niveau/pente PH | +0,01398 | [−0,12976;0,16996] | 1,0000 | Échec |
| G4 Paire robuste vs brut | −0,04288 | [−0,10087;0,01343] | 1,0000 | Échec |
| G5 Paire OLS vs brut | −0,04612 | [−0,09986;0,00774] | 1,0000 | Échec |
| G6 Seuil CAL, résidu robuste | FPR INST 1/8→0/8, TPR 12/40→16/40 | Wilson FPR sup 0,19758 | — | Réussite locale |
| G7 C7 max nul global | 5/64 fausses alertes | Wilson FPR sup 0,17020 | — | Échec |

Pour G3, le gain est négatif sur niveau physique (−0,06312)
et positif sur pente (+0,09109), sans transférer aux deux sous-types
et avec intervalle très large. G2 pénalise le sous-groupe PH_trend
(−0,18178) et G4 pénalise PH_level (−0,14037) et PH_trend (−0,09070).
Toutes les décisions sont disponibles ; couverture 100 % des groupes
éligibles dans ce banc, non de tous les estimateurs individuels.

## Mécanisme d'effacement : physique et instrument

Pente observable absolue médiane, période post-intervention après
32 points de stabilisation (8 groupes de chaque type disposant d'un
segment post-intervention suffisant au macro).

| Vérité du simulateur | Brut | Tendance OLS | Résidu OLS | Tendance robuste | Résidu robuste |
|---|---:|---:|---:|---:|---:|
| Pente physique | 0,07138 | 0,06667 | 0,00464 | 0,06643 | 0,00516 |
| Dérive instrumentale | 0,09799 | 0,10068 | 0,00134 | 0,10147 | 0,00153 |

Le retrait robuste atténue la pente physique observable d'environ
92,8 % et la dérive instrumentale d'environ 98,4 %. La tendance,
contrairement à une nuisance déclarée, est ici le support du
mécanisme physique. Ce résultat ne permet pas de décider si une
pente observée provient d'un système ou de son instrument.

**24/24 paires strictement alias** : mêmes points, mêmes batteries,
mêmes prédictions sur les 344 modèles primaires. Au méso, les 18
paires dont l'intervention physique a déjà eu lieu ont des vérités
opposées et des caractéristiques rigoureusement identiques ; un
classificateur déterministe fondé sur ces observations ne peut
dépasser 50 % de succès sur leurs deux membres à poids égaux.
Les 6 autres paires ont encore la même étiquette au méso (intervention
future). La figure S83_B_alias illustre la première paire de pente
préfixée par l'ordre des groupes, non une sélection favorable.
Voir aussi le cas F3 de normalisation et H8: plus de dimensions
n'éliminent pas une ambiguïté causale du flux.

## Contrôle auxiliaire d'acquisition totale (gel distinct)

Le brut initial ne résume pas explicitement le warmup alors que les
dérivées causales utilisent l'historique du début. La variante
**raw_full** reçoit [0,end), soit les mêmes acquisitions totales que
les dérivées mais 32 points de plus dans ses estimateurs. Les 18
modèles auxiliaires et seuils sont ajustés sur DEV/CAL existants
uniquement, gelés et relus séparément avant HELD. Aucun seuil ni
critère S83-B principal changé. Pas de test confirmatoire ajouté.

| Support→cible | Brut comparable [32,end) | Brut intégral [0,end) | Résidu robuste | Paire robuste |
|---|---:|---:|---:|---:|
| micro→micro | 0,18710 | 0,16774 | 0,13172 | 0,18355 |
| micro→meso | 0,27595 | 0,23605 | 0,25192 | 0,33867 |
| micro→macro | 0,30565 | 0,28742 | 0,24508 | 0,30389 |
| meso→micro | 0,12860 | 0,12224 | 0,18843 | 0,16271 |
| meso→meso | 0,20826 | **0,16869** | 0,21004 | 0,25114 |
| meso→macro | 0,23768 | 0,20318 | 0,24111 | 0,28393 |
| macro→micro | 0,14910 | 0,13498 | 0,16508 | 0,15964 |
| macro→meso | 0,20561 | 0,17707 | 0,23970 | 0,23687 |
| macro→macro | 0,20746 | 0,22991 | 0,21566 | 0,22341 |

Le brut intégral améliore 8 des 9 cellules par rapport au brut à
support de sortie égal. Au méso, même coût en acquisitions :
brut intégral +29 Brier 0,16869, 17/40 TP, 6/68 FP, meilleure
performance descriptive que le résidu robuste (0,21004, 16/40 TP,
7/68 FP). Ceci relativise le seul critère principal G6 favorable ;
sur ce sous-groupe de dérive instrumentale, le brut intégral
a toutefois 2/8 fausses alertes et le résidu robuste 0/8, tandis
que Brier de la pente physique déjà apparue vaut 0,21727 pour
le brut intégral contre 0,50059 pour le résidu robuste. Les
sous-groupes et cette sensibilité ne sont pas de nouvelles
portes. L'option robuste résidu reste localement favorable à
micro→micro et micro→macro mais ne généralise pas. Ce supplément
distingue les questions « à nombre de valeurs de sortie égal » et
« à lectures totales égales », à conserver séparément dans le monolithe
et ses rapports.

## Les 29 champs, C1–C8, neuf orientations, nuls

Le brut +29 vs brut simple : 12/29 ajouts individuels améliorent le
Brier descriptif et 14/29 retraits améliorent le modèle complet ;
paire robuste : 10/29 ajouts et 14/29 retraits favorables. Aucune
sélection post-réserve. Les 23 familles distinctes d'estimands ou
de provenance F3, les classes H4 et les rubriques H8 (les
observables simples sont communes au comparateur) sont étudiées
en ajout, retrait et paires. La totalité des comparaisons avec
Brier par groupe/stratum est dans all_model_scores.csv,
field_add_retract.csv, family_add_retract_pairs.csv. Ni une p-value,
ni un désaccord, ni un résidu ne sont interprétés comme une dimension.

H4 et H8 sur brut : Brier 0,20826 vs 0,20717 (différence locale
0,00109). Sur paire robuste : 0,25114 vs 0,25408 (H8 moins bonne).
Aucune preuve d'un rôle universel. Les classes théoriques
et sous-familles historiques restent séparées. Le registre
held_inventory.json indique le statut de chaque champ sur chaque
vue et horizon ; la dimension spectrale est notamment souvent non
estimable. Aucun zéro physique artificiel. Sur micro certaines
familles supplémentaires sont non estimables ou ont une variance
faible ; ces états restent présents. C7 et C8 de H8 sont des
qualifications, non de nouvelles preuves physiques.

Le gain Brier de la paire robuste vs brut (comparaison principale) :
micro→micro +0,00355, micro→meso −0,06271, micro→macro +0,00176 ;
meso→micro −0,03411, meso→meso −0,04288, meso→macro −0,04625 ;
macro→micro −0,01053, macro→meso −0,03126, macro→macro −0,01594.
Seulement deux cellules positives, toutes exploratoires. Les
orientations dont le support offre déjà la cible ne sont pas des
prévisions futures. C7 global : 5/64 faux (IID 2/22, AR 3/21,
harmonique 0/21), Wilson95 supérieur 0,17020, échec de la porte
préfixée de 0,10. Pas de garantie universelle du nul même sous
l'hypothèse composite concrète utilisée ici.

## Conclusion méthodologique

Conserver les trois vues, sans remplacement silencieux du signal
brut. Une analyse causale doit utiliser des points antérieurs,
indiquer warmup, position physique, unités et durée, refuser les
trous non qualifiés, et appliquer exactement le même opérateur
au nul. Les outils OLS et Theil–Sen constituent des options
explicites, pas un verdict de régime. La vue tendance peut
porter le phénomène physique d'intérêt ; l'accord entre un
résidu, des estimateurs et des signaux de nul ne démontre pas
son origine. La distinction instrument/physique devrait demander
une acquisition indépendante ou un mécanisme qualifié. Les
tests de causalité structurelle ne sont pas une preuve d'efficacité
ou d'une formule universelle telle que TLog. Aucun retour au
seuil 4 ni aucune moyenne inter-ancres à partir de ce banc.

## Reproductibilité et fichiers

- 5 760 batteries F3 (DEV/CAL/HELD, nuls, alias), 6 refus
  structurels contrôlés séparément, 408 modèles et 44 064
  prédictions réservées principales, 16 512 prédictions sur
  48 vues alias (non indépendantes). Auxiliaire : 696
  batteries brutes intégrales, 18 modèles et 1 944 prédictions.
- Audit indépendant principal 222 044 assertions, max écart
  arithmétique 5,3291e−15 ; supplément 5 225 assertions,
  max écart 5,5511e−16. Les audits recalculent les tendances par
  formules alternatives, résumés du signal, rangs de nul,
  produits prédictifs, seuils, pertes, critères et alias.
- Monolithe V3.2.7 reste identique :
  c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7.
  Source publique exacte :
  https://github.com/FindPrint/TLog-Research-Archive/releases/download/s81-conditional-contract-visual-human-audit/TLog_V3_2_7_Universel_Candidate.py
- Gel principal S83_B_PREHELD.zip : 4 929 870 octets, SHA-256
  08794ad0eb943866050a5402318799a6930ec987c1812245859b9086c886dbf3.
  Gel auxiliaire S83_B_WARMUP_PREHELD.zip : 173 410 octets,
  SHA-256 78edbbf0158154ebdce280a6c097e7d7d62762a698faf0ccc794e8bb819fcaab.
  Les deux archives ont été sauvegardées et relues exactement avant
  HELD. Elles sont incluses dans cette archive publique avec
  protocoles et empreintes séparés ; aucun accès au dépôt privé
  nécessaire pour les replays.
- PROTOCOL.md, SUPPLEMENT_PROTOCOL.md, PRE_DEV.sha256, PREHELD.sha256,
  SUPPLEMENT_PREDEV.sha256 et SUPPLEMENT_PREHELD.sha256.
  Les fichiers gzip contiennent les trajectoires synthétiques,
  valeurs des estimateurs et toutes décisions ; le CSV facilite
  le contrôle humain. Les figures PNG/SVG et les scripts de
  représentation sont séparés des pré-gels. Résultats de
  calcul indépendants du moteur actif (inchangé).
- Rejeu isolé, avec le monolithe exact, Python, NumPy, SciPy,
  scikit-learn, Matplotlib uniquement pour figures :
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum -c MANIFEST.sha256
sha256sum -c PREHELD.sha256
sha256sum -c SUPPLEMENT_PREHELD.sha256
python run.py replay-dev --mono /chemin/TLog_V3_2_7_Universel_Candidate.py --out replay_dev
python run.py replay-held --mono /chemin/TLog_V3_2_7_Universel_Candidate.py --fit dev/fit.json --out replay_held
for f in dev/* held/*; do cmp "$f" "replay_$f"; done
python supplement.py dev --mono /chemin/TLog_V3_2_7_Universel_Candidate.py --out supplement_replay_dev
python supplement.py held --mono /chemin/TLog_V3_2_7_Universel_Candidate.py --permit REMOTE_SUPPLEMENT_FROZEN_GO --out supplement_replay_held
for f in supplement_dev/*; do cmp "$f" "${f/supplement_dev/supplement_replay_dev}"; done
for f in supplement_held/*; do cmp "$f" "${f/supplement_held/supplement_replay_held}"; done
python audit.py
python supplement_audit.py
python plot.py
python plot_warmup.py
```
Le groupe HELD est déjà ouvert et archivé : les commandes de
rejeu reproduisent ses résultats ; elles ne lèvent pas une réserve nouvelle.
Aucune donnée humaine, privée ou tierce redistribuée.

Rejeu exact vérifié : **6/6 DEV-CAL et 6/6 HELD principaux, 3/3 DEV-CAL et
3/3 HELD auxiliaires**, soit 18 fichiers relus à l'octet près entre
calcul original et rejeu. Le manifeste SHA-256 et le CRC de l'archive
publique ont été vérifiés.
