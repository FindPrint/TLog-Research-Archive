# S105-B — Triangulation multi-flux et orientation sous budget égal

**Statut : synthétique, 5/8 portes préétablies franchies. Aucune modification du monolithe, aucune validation universelle de la référence 4.**  
Version gelée : `TLog_V3_4_6_Universel_Candidate.py`, SHA-256
`1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`.

## Question

Une acquisition transversale synchronisée peut-elle distinguer deux signes
de mécanisme sans connaître leur ordre temporel ? Quand faut-il au contraire
mesurer le temps ou demander un nouveau flux ? La question ne suppose pas
que les régimes C1–C8 forment une chaîne ni que leurs estimateurs partagent
une dimension commune.

## Plan gelé

- 32 mondes DEV, 60 CAL, 64 HELD (32 PHASE, 32 COUPLE), 16 NOVEL
  non linéaires jamais vus en apprentissage. Deux signes comparés dans chaque
  monde, évaluation groupée. Les 172 mondes utilisent des graines distinctes.
  Les groupes, non les fenêtres ou mesures répétées, sont les unités
  d'incertitude. Une simulation n'établit pas une généralisation réelle.
- Chaque acquisition lit exactement **deux flux × 144 valeurs** (288 scalaires,
  fenêtres emboîtées de 48/96/144) : COMP, flux complémentaire informatif ;
  RED, second capteur redondant sans information sur le signe physique ;
  RANDOM, choix aléatoire préalable dans le monde (35 COMP et 29 RED en HELD).
  Les observations du flux cible sont exactement identiques dans les deux
  signes physiques. Le budget ne comprend pas un capteur oracle caché, mais ne
  modélise pas non plus le coût matériel ou la précision propre de capteurs
  réels. Le comparateur temporel reçoit la chronologie déclarée, une
  information supplémentaire distincte du nombre de scalaires.
- **PHASE** : trois cycles discrets complets avec paires réfléchies exactes ;
  le signe du flux secondaire inverse le sens de progression de phase. Ce
  n'est pas une simulation de chaos ni une preuve de criticité.
- **COUPLE** : couplage instantané positif ou négatif avec un flux cible AR
  et une perturbation additive. **NOVEL** : nouveau couplage quadratique
  signé, stress exploratoire hors loi de référence C7.
- Modèles LR et ExtraTrees (ET), mêmes hyperparamètres déterminés avant
  réserves, ajustés exclusivement sur DEV. Traitement de la dispersion et
  valeurs manquantes sans fabriquer de dimensions ; statuts et catégorie
  distincts ; aucune moyenne inter-ancres. Les IC99 sont des quantiles de
  10 000 rééchantillonnages appariés par monde sur chaque contraste
  préspecifié, pas des IC simultanés pour toutes les comparaisons.
- Le protocole et le code R0 ont été hachés avant tirage. L'export a nécessité
  un correctif d'une seule ligne, sans changement des calculs scientifiques
  ni des réserves : consulter `INCIDENT.md` et `R1.patch`.

## Résultat principal : le temps et la vue transversale ne sont pas interchangeables

Dans PHASE, pour chaque fenêtre complète, `x_i=x_{m-1-i}` et
`y_i=-y_{m-1-i}` dans chacun des cycles. Ainsi les deux multisets
`{(x_i,y_i)}` et `{(x_i,-y_i)}` sont exactement égaux (y compris en
arithmétique machine grâce à la construction réfléchie). Cela vaut pour
les 32 mondes nominaux réservés, les 96 fenêtres correspondantes. Toute
fonction déterministe du multiset doit donner la même réponse aux deux
signes. Sous classes équiprobables, erreur minimale 50 %, Brier minimal
0,25. Le lag croisé orienté
`mean(x[t]y[t+1]−y[t]x[t+1])` (après centrage et échelle locale) peut
distinguer les deux sens à chronologie réellement connue.

Le transfert de cette conclusion à la criticité, au chaos ou à un autre
mécanisme ne suit pas de cette construction. Dans COUPLE, les corrélations
signées sont déjà informatives sans ordre chronologique.

![Orientation et scores réservés](S105_B_observabilite.svg)

| Acquisition et lecture | Brier LR PHASE | ET PHASE | LR COUPLE | ET COUPLE |
|---|---:|---:|---:|---:|
| RED simple temporel | 0,250000 | 0,250000 | 0,250000 | 0,250000 |
| COMP simple transversal | 0,250000 | 0,250022 | 0,006992 | 0,015243 |
| COMP simple temporel | 0,012405 | 0,000336 | 0,007696 | 0,009714 |
| COMP temporel + 29 | 0,012413 | 0,010664 | 0,007737 | 0,039313 |
| COMP temporel + 29 + signes | 0,017782 | 0,154159 | 0,010470 | 0,139873 |

L'exactitude de classification PHASE est exactement 50 % pour COMP transversal,
100 % pour COMP temporel simple dans les deux modèles. Dans COUPLE,
COMP transversal simple atteint 100 % dans les deux modèles. Ces tâches
sont synthétiques et directement liées aux comparateurs physiques simples.
Elles ne constituent pas un test difficile de prédiction de régimes inconnus.

Sur les 64 HELD, les Brier COMP temporel simple sont 0,010051 (LR) /
0,005025 (ET), contre RED 0,25/0,25 et RANDOM 0,152707/0,146259.
Les comparaisons appariées confirment les trois gains préspecifiés
(COMPLEMENT, activité temporelle PHASE, lecture transversale COUPLE).
Les 29 champs n'améliorent pas ces comparateurs temporels simples ; les
contrastes signés supplémentaires non plus. Tous les détails, IC et
prédictions, y compris RANDOM, les variantes par famille C2/C3/C5/C6 et
les 16 NOVEL, sont conservés dans `results.json`.

La loi quadratique NOVEL met à l'épreuve la généralisation : Brier
COMP temporel simple 0,15645/0,28120, +29 0,15717/0,26499,
+signes 0,17268/0,23086. Pour COMP transversal simple 0,25822/0,24183.
Ce petit stress est descriptif, non une confirmation d'un modèle universel.

## 29 estimations individuelles, familles, et C1–C8

2 580 appels de batterie historique F3 ordonnée, 74 820 entrées dont
68 417 disponibles (catégorie incluse) et 6 403 non disponibles.
Les résultats synthétiques complets comprennent les signaux, le statut
typé, l'unité et chacun des 29 champs par rôle et fenêtre.
Les masques et la catégorie SpectralRegime restent séparés.
Les différences sont calculées **sur le même estimand et la même unité**
entre micro→méso puis méso→macro ; aucun agrégat de dimensions hétérogènes.
L'atlas contient 928 lignes de réponse de champ et **36 736 paires
orientées** de classes différentes, au sein et entre les rôles : les deux
orientations sont conservées, comptes valides, opposés, concordants,
zéros. Les paires retournées ne sont pas des observations indépendantes.
Une paire n'est représentée qu'une fois dans le modèle pour ne pas lui
donner une pondération double. Ces signes sont des réponses à des
fenêtres emboîtées et non des latences de cascade ou causalités.

C2, C3, C5 et C6 correspondent aux champs assignés dans le registre H8 de
V3.4.6 ; C1 (étendue et IQR), C4 (lag-1) sont ici des descripteurs bruts,
**pas** des diagnostics indépendants de confinement ou ralentissement
critique. C7 qualifie un nul externe, C8 le support et les limites
d'observation. Toutes les familles restent distinctes. Aucun ordre linéaire
des classes ni verdict physique imposé.

**Limite transversale explicite :** les 29 entrées historiques F3 univariées
ne sont *pas* calculées sur les rangs ou une permutation des couples
transversaux. Même les noms géométriques de cette batterie utilisent des
plongements historiques dont le sens dépend de l'ordre. Les 29 entrées sont
donc exclues de cette représentation par contrat, pas remplacées par zéro.
Le comparateur transversal calcule des quantiles, moments et relations
jointes des paires synchronisées. Le tri lexicographique sert uniquement
à garantir l'identité de l'arithmétique des statistiques invariantes de
multiset ; aucune dérivée, aucun lag, aucun estimateur temporel ne
s'applique à ce tri. Une géométrie de nuage 2D directement observée sans
plongement temporel reste un estimand indépendant à tester ultérieurement.
Le résultat ne compare donc pas toutes les méthodes géométriques
transversales possibles à la batterie temporelle.

## C7 et C8

Le nul C7 externe préspecifié génère un compagnon non synchronisé et
indépendant (loi de fluctuation AR pour PHASE, conducteur AR indépendant
pour COUPLE). Il est conditionné à la famille : 30 CAL par famille.
Il s'agit d'un **nul génératif particulier**, pas d'une permutation
universelle de données réelles ou d'un nul conservant exactement les
marges/spectres de la véritable alternative. Le max sur 214 emplacements
déclarés (18 signatures jointes brutes, 84 mêmes champs entre rôles,
112 différences de fenêtre de même champ/rôle) tient compte des multiples
emplacements testés ; le modèle de standardisation n'utilise que DEV.
Le score rang est calculé contre les max CAL dans la même famille, avec
égalités incluses. Pas de preuve de niveau sous mélange d'hypothèses
ou d'une indépendance causale générale.

- Test C7 principal max : 4/64 faux groupes (6,25 %, borne CP95 supérieure
  unilatérale 13,73 %), détection des deux signes dans 33/64 groupes
  (51,56 %, borne inférieure 40,62 %). **Porte FPR non franchie**, porte
  puissance franchie.
- Contrôle simple C7 brut séparé et descriptif : 1/64 faux groupe, 32/64
  groupes détectés des deux côtés ; aucun remplacement post-hoc du
  test principal par ce résultat.
- C8 : 35 836/41 088 emplacements standardisés disponibles (87,22 %).
  Exemples H8 contrôlés : support régulier accepté, duplication de temps,
  lacune de cadence et coordonnée absente explicitement refusées.
- **Polarité cachée :** l'inversion d'un capteur secondaire produit
  exactement le signal du signe physique opposé sans changer le système.
  Les 64 paires nominales satisfont cet alias. Les Brier COMP temporel
  simple passent de 0,01005/0,00502 à 0,83042/0,90532 si le signe du capteur
  est inversé en silence. Une polarité déclarée inconnue ne permet pas
  d'interpréter physiquement le signe (règle externe explicite, non
  capacité du monolithe de détecter tout biais caché). Une acquisition
  indépendante ou une calibration physique est nécessaire. NOVEL n'a
  aucun nul CAL correspondant.

### Portes (5/8)

| Contraste ou qualification | État |
|---|---|
| Acquisition complémentaire vs redondante, même budget | PASS |
| Transversal COUPLE vs redondant | PASS |
| Temporalité PHASE vs transversal | PASS |
| Apport prédictif des 29 en plus du simple | FAIL |
| Apport supplémentaire des contrastes signés | FAIL |
| C7 contrôle des fausses alertes | FAIL |
| C7 puissance sur les deux signes | PASS |
| C8 couverture + alias exacts | PASS |

## Reproductibilité et provenance

- `protocol.json`, `s105b.py`, `GEL.sha256` : protocole/source avant
  les réserves. `model_preheld_seal.json`, `calibration.json` : scellés
  DEV/CAL. `s105b_r1.py`, `R1.patch`, `finalize_r1.py`, `INCIDENT.md` :
  reprise documentée. Aucun paramètre changé.
- `worlds/` : les 172 mondes **synthétiques** complets (gzip JSON,
  ordre et provenance des observations). `field_atlas.json.gz`,
  `oriented_pair_atlas.json.gz` sont des tables nominales HELD.
  L'ordre des comptes de l'atlas de paires est indiqué par `pair_order`
  dans résultat. Le registre exact des 29 provient du code gelé.
- `results.json` : 24 modèles (Brier, exactitude, probabilités HELD,
  stress NOVEL), critères, audits C7/C8, comparaisons. `resume_verification.json`,
  `replay_verification.json` : ajustements et atlas exacts ; résultat
  rejoué à l'octet près, aucun nouveau monde. `audit.py` et
  `audit.json` : 373 282 assertions, 128 paires recomptées, quatre mondes
  intégralement rejoués depuis leur graine (un par lot), égalité exacte.
  L'audit indépendant d'arithmétique ne constitue pas une nouvelle
  expérience indépendante. Les 234 fenêtres PHASE de l'ensemble des lots
  satisfont l'identité exacte des multisets et le sens de l'aire orientée.
- `figure.py`, `S105_B_observabilite.svg` : figure purement descriptive
  à partir de DEV 0 (exemple déterministe) et des scores réservés.
- Aucun fichier médical, personnel ou privé. Le pickle temporaire des
  modèles n'est pas distribué : la reconstruction des modèles et leur
  hash exact sont contrôlés avant la reprise. Les journaux d'exécution
  initiale, de reprise et de rejeu sont conservés dans le ZIP.

La source V3.4.6 est téléchargée séparément depuis la release S104 :
https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py

Dans le dossier extrait du ZIP (Python et bibliothèques selon
`requirements.txt`, empreinte du monolithe obligatoire), définir sa
localisation puis exécuter :

```sh
sha256sum -c SHA256SUMS.txt
export TLOG_V346="/chemin/TLog_V3_4_6_Universel_Candidate.py"
python finalize_r1.py --replay
python audit.py
# Facultatif, matplotlib 3.10.8 :
MPLCONFIGDIR=/tmp/s105b-mpl python figure.py
```

Pour régénérer les mondes indépendamment des fichiers conservés, copier
les scripts R0/R1, le protocole, `GEL.sha256`, le lanceur et l'audit dans un nouveau dossier.
Exécuter `python s105b.py --workers 2` : le NameError d'export R0 connu
est attendu, pas un résultat scientifique. Exécuter ensuite
`python finalize_r1.py`, puis le rejeu et l'audit. Comparer les hash du
sceau, des atlas et du résultat fournis. Les empreintes exactes sont
conditionnées par l'environnement numérique historique ; toute divergence
doit être quantifiée sans retoucher les critères. La figure est une aide
visuelle, non un test supplémentaire.

**Conclusion.** Un flux complémentaire à coût égal peut révéler le signe
d'un mécanisme, mais une vue transversale peut être aussi exacte qu'une
vue temporelle pour le couplage instantané et mathématiquement incapable
de distinguer un sens de progression. Les 29 champs et les contrastes
ne remplacent pas la mesure manquante. La référence 4 n'est pas testée
ici. Aucune classe C1–C8 n'est redéfinie et V3.4.6 demeure intacte.
