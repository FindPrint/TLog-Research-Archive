# S39 — Audit indépendant du candidat TLog BlackBox / Voie 3

## Verdict et périmètre

**Bon candidat de recherche distinct, non validé comme voie opérationnelle ni nouvelle théorie physique.** Le moteur est compact, lisible, sans dépendance réseau, et comporte des idées différentes de la triangulation native. L'original fourni reste inchangé : 121 469 octets, 2 944 lignes, SHA-256 `3cca2d52173c244017ac0bb65870425620dcff3f282f838f641bd24d8e69ccb1`. En-tête ancien 2.1.0-blackbox-voie3 / schéma v2, constantes effectives 3.0.0-blackbox-discovery / schéma v3. Le fichier ne fait pas partie de ce dossier public d'audit ; fournir le fichier original comme argument aux scripts.

L'inspection statique précède toute exécution : imports bibliothèque standard + NumPy, pas d'appel réseau, de sous-processus, exec/eval dynamique ou de téléchargement. Le seul accès de sortie est l'export HTML sur chemin choisi. Exécution native isolée Python 3.12.16 / NumPy 2.3.5, OpenBLAS mono-thread. **13/13 tests natifs réussis** (voir selftest.txt). Les 13 cas sont des contrôles de fumée sélectionnés, pas un échantillon indépendant de validation opérationnelle. Aucun changement à l'outil V2.5.4, aucune fusion, aucun classement de C5.

## 1. Ce que le moteur fait réellement

- Même formule historique `T_log=(d-4) ln(n)` ; refuse n<2 ou d non fini. Dans le code, l'incertitude sur le seuil 4 n'est pas calibrée, bande fixe [3,5;4,5].
- C1 : Higuchi (repli DFA). C2 : TwoNN (repli D1). C3 : Levina–Bickel (repli PCA 95 % ; participation ratio auxiliaire). C4 : exposant spectral bêta sur ajustement log–log (R²>=0,5, bêta dans [1,3]), entropies spectrale et échantillonnale. C'est une batterie réduite (six estimateurs dimensionnels principaux et auxiliaires spectraux/entropiques) et non la batterie native des 29 champs, ni les quatre tests historiques obligatoires.
- Le nuage est Takens standardisé en univarié, ou multivarié natif (distance standardisée, fenêtre de Theiler). Un pilote SVD global sert alors aux calculs scalaires. Les ancres sont conservées séparément ; forces Tlog projetées à −60°, 0°, +60°, écart signé C3−C1, cohérence directionnelle. Les angles et la bande de criticité sont des choix descriptifs et non des relations dérivées. Une grande dimension estimée n'implique ni divergence ni chaos physique.
- La tomographie balaie quelques longueurs et prend la médiane de plusieurs blocs dans chaque ancre. La lisibilité est proportionnelle à ln(n)/(1+|d−4|) ; elle favorise les grandes longueurs à proximité de 4, non une vérité de structure. Pas de preuve d'un optimum universel.
- La décomposition réel / IAAFT / permutation compare quatre signatures dont l'écart est algébriquement déterminé par deux autres. Les trois proportions sont des énergies heuristiques (seuils 1,35 ; énergie de bruit constante 2), non des entropies informationnelles ni des fractions physiques d'information/chaos. Le rang p utilise le même ensemble de référence pour ajuster et évaluer les substituts, sans symétrie leave-one-out ; calibration indépendante nécessaire.
- Scan : tri de la colonne de contrôle, effet Cohen |d| maximum, comparaison de deux moyennes à quadratique lisse, nul IAAFT des résidus ; autre scan sur volatilité et rugosité locales ; BH séparément par type de cible. Les fenêtres centrées sont rétrospectives. Il ne balaie pas systématiquement tous les flux dans les deux directions, ne teste pas les quatre classes avant/après avec le pipeline complet, n'est pas F1/F2 natif.
- Attribution : seulement retraits unitaires pour m>=3, pas d'ajouts, plafonnée aux 20 premières colonnes ; rôle variable déterminé par heuristique, sans preuve de causalité, synergie ou information propre ; en m=2 effets marginaux forcés à zéro. Audit perturbatif bruit 5 % et préfixe 80 %, une graine par appel ; pas un intervalle de confiance.
- Découverte : résidu de prédiction géométrique locale moins AR ridge, score d'avance relatif (surface/« profond »), puis cartographie de proximité. Ces idées peuvent constituer une voie **exploratoire sur l'information prédictive et la comparabilité**, à côté de F1/F2, et non leur remplacement. La cartographie n'établit pas des classes d'universalité physique : distance standardisée sur la collection courante, partition agglomérative forcée et « isomorphismes » qui sont de simples voisins.
- Export HTML/SVG autonome, CSV, JSON compact : bon potentiel d'outil léger. La version effective, le schéma et les métadonnées de support devront être cohérents.

## 2. Contrôles indépendants exécutés

Protocoles visibles dans audit_blackbox.py et audit_temporal.py ; petits bancs exploratoires fixés, 12 graines nouvelles par famille, n=192, sans ajustement des paramètres au vu des réponses. Pas d'inférence de performance universelle. Les résultats bruts sont conservés dans resultats.json et temporal.json.

| Contrôle | Résultat |
|---|---|
| Formule Tlog pour n=2,d=3/4/5 | −ln2,0,+ln2 ; n=1 non estimable |
| Donnée constante | Indéterminée |
| Déduplication affine/inversion | 2 copies de 3 correctement retirées |
| Lacune de 10 points sur 240 | Préparation conserve bloc 130 ; scan utilise 230 en compactant |
| Blanc/AR1/Hénon indépendants | Régime descriptif attendu 12/12 pour chacune de ces familles |
| Extraction fantôme Hénon/AR1/blanc | 12/12, 0/12, 2/12 respectivement |
| Scan vrai saut / sigmoïde lisse | 12/12 / 12/12 déclarés rupture |
| Scan AR1 stationnaire | 1/12 fausse rupture |
| Alerte quelconque sur blancs / AR1 stationnaires | 11/12 et 12/12 ; une avance « confirmée » dans chaque famille sans événement physique programmé |
| Hénon, réserve causale 100 points, AR2 vs quadratique AR2 | R²=0,10719 vs 1,0 |
| IAAFT 18 itérations | Distribution empirique exacte ; amplitude FFT écart relatif 2,24 % sur témoin |
| Cohens d décalage affine | 1,962 à offset 0 ; 1,29 million à +1e8 ; split 119→171 |
| Contrôle identique à cible | accepté, alors que contrat TLog natif interdit ce cas |
| CSV espaces dans en-têtes | rejet incohérent malgré noms annoncés normalisés |
| Empreinte avec pente fournie mais mauvaise clé | pente 1,5 perdue, sortie 0 identique au cas absent |

## 3. Défauts bloquants à traiter avant adoption

1. **Erreur de retour tuple (alerte profonde univariée).** Vers lignes 1979–1985, takens_embed retourne (nuage,m,tau), mais le code teste len(emb) >=20 sans déballer. La taille vaut 3 ; d_div=d_sat et leur écart vaut zéro, systématiquement. Instrumentation de 37 fenêtres : aucun appel à Levina–Bickel, alors que verdict d'avance confirmé. Le PASS 12 ne valide ainsi que le changement de Higuchi.
2. **Prédiction et temporalité.** Phantom ajuste normalisation et délai sur tout x ; AR compare des plis en utilisant des points postérieurs, kNN peut utiliser des voisins futurs. Modifier uniquement x[120:] change les 80 prédictions initiales de 1,253 et 1,786 au maximum (AR, kNN). Le résidu n'est pas un observable causal en temps réel. Il peut être utile en reconstruction rétrospective si clairement étiqueté. En Hénon, une équation quadratique de référence ajustée sur 140 points retrouve exactement les 100 points futurs par prédiction à un pas ; le gain géométrique sur AR est compatible avec une non-linéarité déjà connue.
3. **Antidatage et préfixe.** Alerte soutenue à deux fenêtres : le code inscrit le temps de la première, pas celui de confirmation (seconde). Le test natif (vrai changement dynamique à 180, changement de moyenne à 270) retourne 183/271 ; les confirmations surviennent aux indices 191/279. L'avance relative de 88 pas ne précède pas le changement physique réel à 180. Même w72/st8 fixés, la taille de baseline passe de 4 au préfixe192 à 11 sur360. Sur 12 témoins avec même préfixe, une excursion aux indices120–179 déclenche une alerte surface sur 12/12 préfixes de192 points ; ajouter seulement la suite jusqu’à640 points rétracte les 12 alertes (baseline de5 à22 fenêtres, w48/st8 figés) ; la normalisation dépend donc de la longueur finale. Le tri de contrôle ne garantit pas le temps physique ; en multivarié le pilote SVD global ajoute une fuite.
4. **Contradiction définie presque tautologiquement.** Higuchi et DFA bornés [1,2] donnent d_sat<3,5. Si C3>4,5, le premier if impose CONTRADICTORY_TENSION et la branche DIVERGENCE est inaccessible lorsque C1 est fini. Le blanc 1D (C1=2, C3=7,60) et blanc IID 7D (C1=2,C3=6,43) donnent contradiction ; Hénon (C1=2,C3=1,39) est saturation. Le contraste peut refléter des objets mathématiques différents plutôt qu'une tension dynamique. Conserver les mesures, qualifier comparabilité par support/estimand, ne pas appliquer indistinctement 4.
5. **Continuité et stabilité numérique.** Le scan sélectionne toutes les lignes finies avant tri ; deux blocs temporels séparés deviennent voisins. Les distances, axes et supports doivent suivre le contrat V2.5.4, particulièrement sur données manquantes, égalités, résolution physique et grands horodatages. La formule sommes cumulées x²−n*mean² de Cohen est instable aux grands offsets ; centrage sûr avant cumul et garde échelle/variance nécessaires. Ne pas transformer un défaut numérique en alerte.
6. **Nuls et multiplicité.** IAAFT n'est qu'approximatif (2,24 % écart FFT dans un contrôle) et sans seuil documenté de convergence. Les 8/14 et 9/15 surrogats du pipeline principal limitent la granularité p ; p_min 1/9 et 1/15 pour décomposition, 1/10 et 1/16 pour Phantom. Les critères exploratoires p<=0,15 et p<=0,12 ne sont pas une garantie FPR≤5 %. Les deux BH séparés ne contrôlent pas nécessairement l'union des détections ; le scan quadratique confond sigmoïde et rupture. Tester nuls lisses à bande physique, rangs re-calculés symétriquement, correction de la famille totale des scans, fréquence d'alerte par trajectoire.
7. **Empreinte mal définie.** Documentation 7D, sortie 8D ; `tomo_slope` cherche une clé absente au lieu de `scale_tomography.gradients.dDelta_dlogn`, toujours zéro. Les données manquantes sont remplacées par valeurs fixes qui imitent des mesures valides, proximité non fiable ; d_div−d_sat redondant ; normalisation globale fait dépendre des voisins de la liste des systèmes. Calibrer sur références gelées, masque de disponibilité, mesure de redondance, seuil d'acceptation indépendant, et ne jamais déduire une classe physique de la proximité.

## 4. Recommandations pour une voie 3 de recherche

Garder architecture en deux outils côte à côte : V2.5.4 gelé pour les 29 champs/C1–C4/F1–F2 et BlackBox original v3 intact comme **prototype**. Toute correction dans une version candidate distincte, après tests de non-régression ; pas d'expériences embarquées ni d'exécution dynamique.

A. Corriger les défauts logiciels (tuple, timestamps confirmation, causalité/prefixe, stabilité numérique, support et empreinte) avant de changer les seuils. Produire résultats nuls/échecs et état non estimable plutôt que repli silencieux.
B. Protocole prédiction : apprentissage sur préfixes uniquement, validation chronologique à horizon identique, échelles/retards ajustés seulement en apprentissage, normalisateur gelé, purge au moins égale au support temporel, comparaison AR/VAR, quadratique, persistence, kNN et modèle physique disponible. Score de gain conditionnel, risques sélection/abstention et intervalles par trajectoire indépendante.
C. Protocole loupe : entrées natives identiques et mêmes groupes, axes orientés contrôle/cible, C1–C4 et 29 champs complets séparés du moteur léger. Ablations par ajout et retrait, flux propres et communs, témoin redondance/interaction d'ordre supérieur, nuisance d'observation (gain, biais, bruit, trous, cadence), profils avant/autour/après seuil. Comparer V2.5.4, BlackBox brut, BlackBox corrigé, comparateurs simples et combinaison sans prétendre à une cinquième classe.
D. Pour l'annonce d'une structure nouvelle : définir vérité indépendante, transfert réserve inter-systèmes, même budget, comparaison aux invariants et mécanismes déjà connus. Déclarer l'échec si le gain n'est pas reproduit. Une similitude de signatures ou un résidu non linéaire ne suffit pas à établir une nouvelle observable physique.

## Reproductibilité et limites

```bash
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python ORIGINAL.py --selftest
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python audit_blackbox.py ORIGINAL.py > replay_resultats.json
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python audit_temporal.py ORIGINAL.py > replay_temporal.json
sha256sum -c SHA256SUMS.sha256
```

Les scripts refusent une empreinte source différente. Aucune donnée réelle nouvelle, benchmark Ising ni comparaison complète native 29 champs n'ont été exécutés dans cet audit du candidat ; cela reste à faire séparément après les corrections. Pas de conclusion sur efficacité universelle, phase nouvelle, causalité, information irréductible ou criticité universelle. Le diagnostic porte sur la version exacte fournie.
