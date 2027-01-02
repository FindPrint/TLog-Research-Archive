# S117-D — Réplication biologique FRAP sur l'actine des épines dendritiques

## Source indépendante et contrat de mesure

G. Di Credico, S. Pelucchi, F. Pauli, R. Stringhi, E. Marcello, V. Edefonti (2025), [*Nonlinear mixed-effects models to analyze actin dynamics in dendritic spines*](https://doi.org/10.1038/s41598-025-87154-w), Scientific Reports 15, 5790. [Article intégral PMC11833086](https://pmc.ncbi.nlm.nih.gov/articles/PMC11833086/). Les auteurs publient un modèle hiérarchique et le jeu expérimental avec [FRApp (CRAN)](https://cran.r-project.org/web/packages/FRApp/) et leur [dépôt officiel](https://github.com/gioiadc/FRApp), licence GPL≥3 du package. Source exacte : FRApp v1.1.0, `data/FRAPdata.rda`, 68 540 octets, [Git blob 18aeb3944fed6b3e841e4fa72b541ac2df17ad67](https://api.github.com/repos/gioiadc/FRApp/git/blobs/18aeb3944fed6b3e841e4fa72b541ac2df17ad67), SHA256 dans le JSON. Ni les fichiers auteur ni les dérivés par spine ne sont redistribués ici.

L'expérience est indépendante de S116-D (Snf1 de levures). Il s'agit d'actine dans des épines dendritiques de cultures de neurones, avec deux modalités : SCR témoin et SH (CAP2-shRNA). Le photoblanchiment et le recouvrement sont décrits par les auteurs, qui appliquent une correction double via une région non blanchie et trois observations préflash. Le tableau R contient **uniquement** l'intensité déjà normalisée et les identifiants temporels/biologiques ; les mesures brutes de référence, la région géométrique calibrée et le fond ne sont pas présents. Nous ne transférons donc ni la correction instrumentale de S116 ni ses poids appris. Le mécanisme moléculaire de recouvrement diffère (actine contre localisation nucléaire Snf1), mais le contrat de prédiction futur est comparable. Ce n'est pas une étude clinique et aucun seuil de bifurcation ni dimension géométrique indépendante n'est mesuré.

La version 1.1 contient initialement 8 840 lignes, 136 spines de 65 observations. Le seuil publié d'intensité initiale normalisée ≥0,6 exclut précisément les quatre spines attendues (3 SCR et 1 SH) ; la sélection reproduit les 132 spines/8 580 observations dont parle l'article. Les spines sont imbriquées dans les neurones, eux-mêmes dans six cultures. Pas de pseudo-réplication temporelle. Cadence 1,56 s sur 99,84 s. Les quatre premières cultures donnent 70 spines d'apprentissage ; les deux dernières sont totalement réservées (62 spines). Deux cultures ne suffisent pas à une généralisation confirmatoire inter-laboratoires. Les cadres des données brutes restent nécessaires pour qualifier l'image, l'artefact ou le contexte.

Fenêtre de 48 observations initiales ; cible médiane des 15 dernières observations, avec deux observations intermédiaires inutilisées. Le modèle n'apprend qu'en DEV, et la même durée et le même budget sont conservés pour les comparaisons. Les caractéristiques incluent témoins de dispersion, autocorrélation et pente ainsi que les 29 champs F3 et leurs familles, sans les moyenner. L'ajustement exponentiel sur préfixe et les modèles rationnel et exponentiel étiré sont des comparateurs indépendants du modèle d'apprentissage statistique. Le contrôle est la condition connue, jamais la cible.

## Résultats numériques

- 132 batteries F3, 3 828 champs demandés, 3 019 disponibles. Quatre champs restent entièrement non estimables (MFA_Dim, MaxLyapunov, MultifractalDeltaAlpha, SingularityFmax), SpectralDimension 20/132, LocalPCA 35/132, GraphDimension 78/132, DFA_Dim et Hurst 123/132. Cela confirme que la disponibilité varie avec le support et qu'il n'est pas licite d'inventer des valeurs manquantes.
- 62 spines réservées (34 SCR, 28 SH) issues de deux cultures (20 et 42 spines). Ces nombres ne doivent pas être interprétés comme 62 cultures indépendantes.

### Pronostic de la récupération future

MAE en intensité normalisée, moins est meilleur. Persistance directe : **0,063658** ; récupération monoexponentielle : 0,081143 ; rationnelle : 0,087519 ; exponentielle étirée : 0,092845. Ces modèles ont été ajustés exclusivement sur le préfixe. Les 3 formes de relaxation et les 2 modèles supervisés BASE sont ici moins bons que la simple persistance ; l'allongement idéalisé du recouvrement n'est pas nécessairement une bonne extrapolation d'un plateau fluctuant.

| Familles | Ridge | ExtraTrees |
|---|---:|---:|
| BASE | 0,070657 | 0,072514 |
| C6 seule (hypothèse issue de S116-D) | 0,090553 | 0,073793 |
| C2 | 0,071828 | 0,070899 |
| C3 | 0,073422 | 0,072393 |
| C5 | 0,069323 | 0,072012 |
| C2+C3 | 0,073193 | 0,072289 |
| C2+C5 | 0,069322 | 0,072164 |
| C2+C6 | 0,094276 | 0,071434 |
| C3+C5 | 0,073409 | 0,069788 |
| C3+C6 | 0,089293 | 0,069964 |
| C5+C6 | 0,090652 | 0,073059 |
| C2+C3+C5 | 0,075458 | 0,070567 |
| C2+C3+C6 | 0,090255 | 0,071159 |
| C2+C5+C6 | 0,093299 | 0,071074 |
| C3+C5+C6 | 0,093162 | 0,072403 |
| C2+C3+C5+C6 (29) | 0,095138 | 0,073604 |

C6 n'améliore pas les deux modèles, contrairement au résultat descriptif de S116-D. L'ensemble complet les dégrade aussi. C5 et C2+C5 obtiennent seulement de faibles gains apparents conjoints, 2/15 sous-ensembles ; ils restent moins bons que la persistance. C5 réduit la MAE Ridge de 0,00133 et ET de 0,00050, mais sa lecture par culture ne montre pas un avantage stable dans les deux modèles (culture 5 : Ridge s'améliore, ET se dégrade ; culture 6 : situation inverse). Les 58 scores des champs ajoutés individuellement, les 30 scores de familles et leurs scores stratifiés par culture et condition sont conservés dans le JSON. Aucun sous-ensemble choisi après coup pour le moteur. La comparaison est un test d'une hypothèse de contribution familiale sur un nouveau jeu, pas le transfert d'une calibration de S116 (mécanismes et mesures différents).

### Problème inverse : biais de lecture et modèle de retour

Pour chaque trajectoire, deux courbes ajustées R1 et R2 strictement positives sont des explications compatibles avec une même forme observée si le gain instrumental compensateur G2/G1 = R1/R2. Cette identité mathématique est exacte, mais la plausibilité physique du gain dépend d'une calibration indépendante.

Sur 62 spines HELD, 61 paires positives qualifiées pour chacune des deux comparaisons. Sur la grille d'acquisition observée, le gain compensateur maximal relatif requis est médian 26,58 % pour monoexp/rationnel, 25,63 % pour monoexp/étiré ; les familles ne sont donc pas généralement proches. Cependant **2/61** paires monoexp/rationnel sont compatibles avec une variation de gain ne dépassant pas un seuil hypothétique de 2 % et impliquent des demi-temps différents, jusqu'à un facteur **1,895**. Pour monoexp/étiré, 1/61 paire passe et son ratio de demi-temps est 1,014. Le seuil de 2 % n'est pas un certificat de précision du microscope ; il caractérise une ambiguïté conditionnelle chiffrée sur des courbes ajustées à des données réelles. Aucune mesure d'un biais caché ou d'un coefficient de diffusion n'a été faite. Les demi-temps sont des paramètres de modèles, pas des observations directes indépendantes.

C1 et C4 : lecture physique descriptive de récupération. C2–C6 : réponses hétérogènes et disponibilité variable des 29 champs ; C7 : comparaisons de modèles, pas de nul statistique de criticité ; C8 : limite métrologique et identifiabilité du problème inverse. Ni le ralentissement critique ni un chaos physique, ni la référence 4, ne sont testés par cette réponse FRAP. Aucun ajout au monolithe recommandé.

## Rejeu

Le script original prend le fichier RDA auteur, le monolithe V3.5.0 figé et les fonctions de traitement communes à S116-D (code public gelé), tous identifiés dans le résultat par empreinte. Les dépendances Python additionnelles sont rdata 1.1.0 et xarray 2026.12.0, utilisées pour lire le fichier RDA sans lancer de code provenant du package auteur. Aucun fichier tiers n'est livré. Exemple :

```sh
python run.py --source FRAPdata.rda --core TLog_V3_5_0_Universel_Candidate.py \
  --s116-code ../S116/D/run.py --output replay.json
cmp result.json replay.json
```

Les fichiers individuels dérivés restent privés. Les mesures originales proviennent de la source officielle citée. Tous les modèles ont été fixés avant l'analyse des valeurs (en connaissant toutefois le texte publié par les auteurs). Les résultats n'autorisent aucune calibration agnostique générale sur des mécanismes différents.

Vérification finale : deux exécutions indépendantes ont produit exactement les mêmes octets pour le JSON agrégé et les résultats dérivés privés (comparaisons `cmp` réussies). La reproductibilité de ces calculs n'est pas une preuve de l'identification physique.
