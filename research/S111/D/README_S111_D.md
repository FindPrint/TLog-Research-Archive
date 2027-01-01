# S111-D — Métrologie physique fréquentielle : première qualification, pas validation universelle

**Statut :** `DESCRIPTIVE_CONDITIONAL_NOT_CONFIRMED`. V3.5.0 conservée intacte (SHA-256 `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be`). Aucun apprentissage, aucune nouvelle calibration de D ni de R, aucun changement de moteur.

## 1. Question et résultat principal

Peut-on confronter une observation réelle à une référence calibrée, mesurer leur différence séparément à plusieurs échelles et repérer les changements de protocole qui rendent le signal trompeur ?

Sur une nouvelle source expérimentale du NIST, les résultats illustrent cette question : **les deux voies mesurées ne sont pas indépendantes et l'incertitude rend 474/494 contrastes d'échelle non résolus**, lorsque les bandes publiées sont utilisées conditionnellement. À une frontière de fréquence documentée, les 13 colonnes de PSD réagissent de façon hétérogène : 11 baisses et 2 hausses alors que le protocole de génération change. Ce n'est ni une preuve de régime physique ni une validation de la référence 4. C'est une illustration réelle de la nécessité d'un contrat d'observation C8.

## 2. Protocole et provenance

Le contrat de qualification `go_no_go_v1.md` est conservé avec son empreinte. Le protocole spécifique `nist_protocol_v1.md` a été gelé après lecture des métadonnées et des deux lignes d'en-tête mais avant l'inspection des lignes numériques. Les valeurs physiques proviennent d'une publication déjà consultable et dont le résumé décrit globalement un accord : le présent calcul ne prétend pas constituer une réserve aveugle ou une réplication externe.

- Article : [Thomas et al., CPEM 2026, DOI 10.1109/CPEM68396.2026.11756102](https://www.nist.gov/publications/traceable-validation-calculable-quantum-based-rf-waveforms).
- Données : [NIST PDR DOI 10.18434/mds2-4078, v1.0.0](https://data.nist.gov/od/id/mds2-4078), et [catalogue fédéral, accès et licence](https://catalog.data.gov/dataset/traceable-validation-of-calculable-quantum-based-rf-waveforms).
- Trois fichiers (122 796 octets au total), tailles et SHA-256 conformes au catalogue : `Readme.txt` 4 054 octets, `Fig1_data.csv` 71 330 octets, `Fig2_data.csv` 47 412 octets. Les sources n'ont pas été modifiées.
- **Anomalie de métadonnées conservée :** le README original laisse le DOI d'en-tête vide et cite `10.18434/mds2-3156`, qui correspond à une autre publication VHF-JAWS de 2024 ([notice distincte](https://catalog.data.gov/dataset/vhf-josephson-arbitrary-waveform-synthesizer-ieee-transactions-on-applied-superconductivit)). Les deux catalogues officiels du jeu étudié, les titres, les noms des fichiers et leurs trois empreintes établissent l'identité opérationnelle `mds2-4078`. Nous ne corrigeons pas silencieusement la source. Le jeu 3156 n'a pas été consommé.
- L'objet mesuré est la sortie d'un synthétiseur de formes d'onde à jonctions Josephson, pour des sinusoïdes de 50 MHz à 3 GHz. Le signal du VNA est étalonné par une chaîne traçable à une référence de puissance puis par des standards sur puce. Les colonnes forward/backward sont mesurées par le même VNA; les sorties calculées sont issues du modèle physique, et les différentes fréquences sont des observations du même dispositif.

L'axe déclaré (f) est la fréquence fondamentale en GHz. Les fréquences de Fig1 et Fig2 coïncident exactement et sont strictement croissantes. Il y a 295 fréquences entre 0,05 et 3 GHz, sans interpolation. Un audit structurel complémentaire constate que 2,40 GHz manque dans la grille de pas nominal 0,01 GHz. Le saut 2,39→2,41 est donc conservé : aucune compaction et aucune estimation d'un échantillon manquant.

| Porte de qualification | Verdict NIST |
|---|---|
| Q1 — source, licence, unités, empreintes | Oui; réserve documentaire sur le DOI dans le README |
| Q2 — indépendance instrumentale | Partielle : référence étalonnée, mais forward/backward communs, calcul physique non assimilé à un second capteur |
| Q3 — groupes indépendants DEV/HELD | Non : identifiants de répétitions/acquisitions manquants |
| Q4 — axe multi-échelles déclaré | Oui, fréquence; **pas** dimension ni chronologie |
| Q5 — référence dimensionnelle | Non : aucune variation mesurée de D indépendamment |
| Q6 — complémentarité à coût égal | Non : coût et groupes indépendants non disponibles |

Le qualificatif « indépendante » s'applique à la chaîne physique de référence, non à toutes les colonnes ni à une cohorte réservée. Aucun score prédictif ou test de R n'est donc calculé.

## 3. Contrat exact en dB

On conserve les deux directions distinctes. Pour une direction, (M(f)) et (C(f)) sont les valeurs normalisées mesurée et calculée, déjà en dB d'après les en-têtes. On définit le résidu (r=M-C). Soient (u_M,u_C) les demi-largeurs d'incertitude élargie (k=2) publiées.

**Condition :** si les deux valeurs vraies se trouvent dans leurs bandes respectives, leur différence appartient à :

```
I(f) = [r(f) - u_M(f) - u_C(f), r(f) + u_M(f) + u_C(f)].
```

Pour un rapport d'échelles b = 2, 4, 8 et des fréquences réellement présentes f, bf :

```
Δr = r(bf) - r(f)
ΔI = [L(bf) - U(f), U(bf) - L(f)]   avec I = [L, U].
```

Une borne strictement positive ou négative qualifie une orientation **uniquement sous la condition écrite**. Les bandes (k=2) ne sont ni bornes certaines ni intervalles avec couverture conjointe garantie. L'absence de matrice de covariance ne doit pas être remplacée par une indépendance supposée. Aucun taux de couverture probabiliste ni test p n'est déduit de ces comptages. Le ratio d'échelle est sans unité, mais la pente Δr/ln b reste en dB par logarithme d'échelle, **pas** une dimension D ni une énergie. Aucune conversion dimensionnelle ou exponentielle n'est inventée.

Les calculs d'intervalles et des signes utilisent des rationnels exacts issus des décimaux des CSV. La pente logarithmique est une valeur d'affichage. Le signe est laissé non résolu dès que zéro appartient à l'intervalle (sauf zéro exact).

## 4. Résultats NIST

### Résidus par fréquence

| Direction | Zéro compatible / non résolu | Négatif conditionnel | Positif conditionnel |
|---|---:|---:|---:|
| Forward | 258 | 37 | 0 |
| Backward | 260 | 35 | 0 |
| Total descriptif | 518 | 72 | 0 |

Les 590 lignes ne sont pas 590 expériences indépendantes.

### Différences à échelle doublée, quadruplée ou octuplée

| Direction | Rapport | Non résolu | Positif conditionnel | Négatif conditionnel |
|---|---:|---:|---:|---:|
| Forward | 2 | 142 | 3 | 0 |
| Forward | 4 | 64 | 6 | 0 |
| Forward | 8 | 27 | 5 | 0 |
| Backward | 2 | 143 | 1 | 1 |
| Backward | 4 | 68 | 2 | 0 |
| Backward | 8 | 30 | 2 | 0 |
| **Total** | | **474** | **19** | **1** |

Toutes les 106 paires franchissant le seuil documentaire 2,37 GHz restent non résolues. Les ratios sont exacts; les intervalles, fréquences et signes sont fournis dans `results/scale_contrasts.csv`. Les paires se chevauchent, leurs nombres n'ont donc aucune interprétation comme n indépendant.

### Offset instrumental commun : hypothèse explicite, pas attribution

Sous le modèle hypothétique « un offset additif constant en dB explique tous les résidus », il doit exister une valeur dans l'intersection de toutes les bandes. Sur les fréquences intégrales les intersections sont vides dans les deux directions. Exemples d'intervalles disjoints : forward à 0,56 GHz (borne basse −0,10424 dB) et 0,06 GHz (borne haute −0,40968 dB); backward à 0,49 GHz (borne basse −0,07000 dB) et 0,12 GHz (borne haute −0,18467 dB). Ces inégalités suffisent conditionnellement pour rejeter **cette explication seule**.

Sur le sous-domaine strictement au-dessus de 2,37 GHz, en revanche, l'intersection commune des 124 intervalles des deux directions est compatible avec un offset entre −0,30382 et −0,06460 dB. Cela ne prouve pas l'existence d'un tel biais, ni sa cause. Les incertitudes sont élargies et non garanties simultanément. La coupure provient de la documentation, non d'une optimisation sur les résultats.

### Frontière d'observation connue

Le catalogue décrit une modification de longueur du motif delta-sigma (facteur 100) pour (f>2,37) GHz, distincte d'une dégradation de justesse électrique. Entre les fréquences réellement adjacentes 2,37→2,38 GHz, les treize colonnes de PSD aux courants de biais −3 à +3 mA ont les différences suivantes (dB de densité spectrale, comparaison dans la même unité) :

| Courant (mA) | Δ PSD (dB) |
|---:|---:|
| −3,0 | −11,074 |
| −2,5 | −13,565 |
| −2,0 | −11,126 |
| −1,5 | −5,547 |
| −1,0 | −1,678 |
| −0,5 | +0,043 |
| 0,0 | −0,093 |
| +0,5 | +0,315 |
| +1,0 | −1,478 |
| +1,5 | −6,336 |
| +2,0 | −10,551 |
| +2,5 | −11,868 |
| +3,0 | −10,498 |

Ces variations sont calculées sans agrégation entre colonnes; la source n'assigne pas ici de bandes PSD ni d'identifiants de répétitions. Onze signes négatifs et deux positifs ne constituent donc pas une détection confirmatoire, et l'origine causale de chaque colonne reste non établie. La connaissance d'un changement de protocole n'est pas déduite du graphique; elle vient de la documentation primaire. L'exemple montre pourquoi un motif signé ne devrait jamais être assimilé à un changement de classe C1–C6 sans qualifier C7 et C8.

## 5. Pistes physiques suivantes, sans données fictives

Deux autres dépôts sont nouveaux dans ce volet; la qualification réelle s'arrête avant lecture de valeurs physiques.

- **GRISI**, [DOI 10.5281/zenodo.21258515](https://zenodo.org/records/21258515), [DataCite](https://api.datacite.org/dois/10.5281/zenodo.21258515), CC BY 4.0 confirmée. Le dispositif portable combine pression optique et température, avec étalons externes PTB et IMT, acquisition à 1 Hz après agrégation ×4. La source annonce PTB, deux plages de pression et six cycles IMT, mais le dossier mentionne incohéremment neuf fichiers de référence alors que six noms sont listés. Les fichiers de référence IMT sont beaucoup plus petits que les séries brutes; synchronisation et support commun non vérifiés. Quatre routes de téléchargement du même fichier et l'API d'inventaire Zenodo ont retourné HTTP 403; aucun contenu de mesure récupéré. La future étude devrait garder PTB entier pour développement et IMT entier réservé par cycle, vérifier les fuseaux/horodatages, la résolution de référence et les recouvrements de pression, et respecter les incertitudes de chaque étalon. Même en cas de succès, elle ne permettrait pas d'identifier universellement D=4.
- **Q-SCALE**, [DOI 10.5281/zenodo.11068317](https://zenodo.org/records/11068317), CC BY 4.0. Les six stations co-localisées à un même site turinois mesurent PM avec des capteurs optiques; la référence est une mesure officielle par atténuation bêta; les médianes exportées agrègent les mesures minute/heure et les bases de temps déclarées sont différentes (UTC vs UTC+1). La source brute ZIP est restée inaccessible HTTP 403. Une seule station officielle n'offre pas de réplication externe; incertitudes instrumentales, mesures brutes non agrégées et autonomie des lots non démontrées.

**Priorité proposée pour un futur test physique :** des acquisitions indépendantes (plusieurs appareils et deux laboratoires), avec étalon indépendant documenté à chaque observation, covariance ou composantes communes de calibration déclarées, répétitions physiquement disjointes et budget mesuré par instrument. Avant de tester une référence R, il faut en plus un axe spatial et une dimension géométrique indépendante variable autour du seuil, ainsi qu'une observable physique non calculée à partir de ces mêmes 29 estimateurs. Le présent volet ne répond pas à cette dernière exigence.

## 6. Reproductibilité et clôture

- Les 3 SHA256 source et tailles sont revérifiés par le calcul et le contre-audit.
- 11 587 assertions dans `audit_nist.py`; 5 700 comparaisons dans `audit_independant.py`, algèbre décimale indépendante, exhaustivité des paires et intersections vérifiées.
- Deux exécutions produisent exactement les cinq fichiers de résultats à l'octet.
- Contrats gelés, provenance, données dérivées, code et empreintes inclus. Les points physiques de référence ne sont pas convertis à une dimension artificielle et V3.5.0 reste gelée.

Dans un répertoire où l'archive est extraite :

```sh
sha256sum -c SHA256SUMS.txt
python3 fetch_sources.py
python3 audit_nist.py --out replay
python3 audit_independant.py --results replay --out replay/audit_independant.json
diff -r results replay
```

Python 3 avec bibliothèque standard. Accès HTTPS public NIST pour récupérer les trois sources exactes. En cas de téléchargement bloqué, récupérer manuellement les mêmes fichiers depuis les URLs inscrites dans le registre et vérifier les empreintes; ne jamais remplacer les valeurs par des données synthétiques. Aucun coût, aucun contact avec les auteurs.

**Verdict scientifique :** on avance en distinguant la réponse d'un instrument, la réponse attendue par un modèle, le support d'observation et l'incertitude. Aucun résultat de ce volet ne légitime un nouveau coefficient universel, une calibration automatique de la référence 4, ni un nouveau monolithe. Pour sortir des cycles simulés, il faut maintenant une expérience véritablement indépendante, pas seulement plus de fréquences d'un seul dispositif.
