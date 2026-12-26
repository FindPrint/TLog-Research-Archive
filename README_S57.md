# F25–S57 — TLog V3.2.1 : qualification de l'outil universel
26 décembre 2026. **Révision technique et métrologique, non validation scientifique de la théorie.**

## Livraison et portée

Un seul monolithe autonome courant est proposé : **TLog_V3_2_1_Universel_Candidate.py**, version interne 3.2.1-candidate-s57, gel final R2, 1 311 010 octets, SHA-256 **db90cdfc0da8e4d132cb40b00271ddf22e85cd9f530232c7c840bae57f7355f3**. V3.2.0-S55A et V3.1.0 restent des références gelées (respectivement eb8ed3c75e3b2fece07d8496664777f43e527691641a96f63d765aed28b97bbf et d147db35c3ae44609d1c4682f2b4e6dade9c9ac4eb30ce4386dd6f1b9473369f). Les deux textes théoriques, quatre classes et 29 champs restent présents. Les versions intermédiaires b9/R1 sont conservées uniquement comme preuves de développement dans l'archive, pas comme outils concurrents.

Le code reste un fichier Python lisible, statique, avec NumPy/SciPy, sans nouvelle dépendance externe, blob compressé, source exécutée dynamiquement ajoutée, acquisition réseau ou données expérimentales embarquées. Les 19 sections et le fichier canonique complet sont scellés; le hash brut du fichier et le manifeste externe restent la référence de vérification indépendante. Voir [guide](GUIDE_V3_2_1_FR.md). Les recherches et les scripts de test sont dans les archives séparées.

## Qu'est-ce qui a réellement changé ?

**A. Croissance locale qualifiée.** Les fonctions natives et F3 historiques sont préservées; leurs docstrings précisent leurs limites. Un nouveau mode opt-in refuse le calcul sur entrée non qualifiée (lacunes, résolution insuffisante, ordre non temporel déclaré) et distingue pente numérique par pas et conversion à un temps physique déclaré. Il rend accessibles m, tau, Theiler, horizon, nombres de paires positives/non représentables et intersection fixe/dynamique. L'horloge déclarée n'est pas vérifiée automatiquement; la pente locale ne devient pas un exposant de Lyapunov physique ni un détecteur de chaos.

**B. Métrologie des 29 champs.** Mode opt-in de qualification, valeurs historiques conservées sur les cas valides, types numériques/catégoriels séparés, résolution, disponibilité et support explicite. D2 natif : trace des plateaux et dimensions réellement calculées par replay, avertissements numériques localisés par m; F3 : pente de grille distincte, aucun plateau inventé. Les résultats non estimables ne sont pas remplacés par zéro, et un zéro calculé ne prouve pas une propriété physique nulle. C4 reste un ensemble de témoins, pas une preuve autonome. Le contrat typé est explicitement propre à chaque backend lorsqu'ils ne mesurent pas la même chose (D2, D1, Hurst/RS, PCA fractionnaire, supports TwoNN/LB, etc.).

**D. Gestion des flux.** Nouveau contrat de support multi-flux par clés temporelles exactes ou identifiants, horloge déclarée, unités, acquisition nominale et distincte déclarée, valeurs manquantes, support commun utilisable et support propre. Pas de réindexation silencieuse, interpolation, causalité automatique ou sélection adaptative. Les différences signées cible moins contrôle sont uniquement descriptives et réservées à des observations comparables.

**E. Portabilité séparée.** Le contrôle historique S45 exigeant ses anciens octets reste intact. Le profil portable déjà certifié est vérifié indépendamment; toute exécution est étiquetée selon le processeur rapporté par le système invité, pas le nom de job ou une approximation. Les divergences flottantes et les statuts/rangs sont testés séparément, sans prétendre que toutes les valeurs brutes sont universellement bit-identiques entre plateformes. Le workflow de contrôle AMD/Intel se trouve sur une branche dédiée et ne remplace ni ne désactive le workflow strict de main.

## Résultats locaux complets

| Contrôle | Résultat |
|---|---:|
| S57-A, autotest intégral exact R2 | **134/134** (107 historiques +27 nouveaux) |
| S57-A, deux réserves logicielles 24×2 backend | **498/498 chacune**, JSON exact au rejeu |
| S57-B, contrôle indépendant principal | **1 654/1 654** |
| S57-B, contrôles indépendants ciblés | **239/239**, soit 1 893/1 893 assertions avec recouvrements |
| S57-D, support multi-flux | 17/17 intégrés et 3 911/3 911 vérifications externes ; mode optimisé exact |
| S57-R, parité brute avec parent S56 | **5 220/5 220** (90 vues, 36 groupes, 29×2), sorties et types exactement égaux |
| S57-R, audit structurel | 292 fonctions historiques, 22 fonctions nouvelles, zéro suppression, aucune nouvelle exécution dynamique |
| S57-E, Intel guest réel (deux profils) | six empreintes historiques exactes chacun, 21/21 adversariaux, autotests R2 complets réussis tous deux |

Les assertions se recoupent entre audits; ne pas les additionner comme expériences indépendantes. Les 90 vues R proviennent des archives synthétiques S56-C et constituent un panel de régression, pas une nouvelle batterie physique réservée. Les champs bruts sont préservés bit à bit sur les cas testés dans un même environnement. Sur les deux profils Intel, 8 valeurs natives et 3 F3 changent numériquement entre profils; 0 différence de statut, 145 statuts de préflight et 58 qualifications, deux cas décimaux et contrat multi-flux cohérents. La parité intra-profil avec parent reste exacte.

## Défauts retrouvés, corrigés, et conservés dans l'audit

1. b9f80… : lecture JSON numérique ordinaire des timestamps décimaux à grande époque arrondissait deux instants distants de 1 ns à même valeur. Test indépendant reproduit faux point commun et différence signée. R1 traite les tokens d'horodatage décimaux exactement et refuse mesures décimales à débordement ou sous-flux. R2 reprend la correction, contrôles ciblés exacts. Les arrondis déjà effectués en amont ne sont pas récupérables.
2. R1 : métadonnées F3 CorrelationD2 héritées du plateau natif, alors que le moteur F3 calcule une pente sur grille; D1, Hurst/RS et autres différences de support/backend demandaient également des libellés distincts. R2 corrige le contrat de mesure, sans modifier les valeurs brutes.
3. Un témoin historique de D2 avec 1 065 avertissements RankWarning est reproduit exactement et conserve None (absence de plateau). Cela ne signifie pas que toutes les pentes ayant généré un avertissement ont été sélectionnées, ni que tout estimateur de dimension est invalide.
4. Les essais interrompus sur hash intermédiaires (code130) et les défauts de harnais de test sont archivés et non imputés comme contrôles finaux réussis.

## Limites scientifiques

Cette version n'introduit **ni nouvelle classe C5, ni seuil physique validé, ni nouveau mécanisme de causalité, ni segmentation universelle**. Le résultat S56 demeure: une pente positive peut être stable à plusieurs cadences alors que le système latent contracte. Les expériences restent séparées, avec les contradictions, analyses avant/après, contrôles de support, refus et résultats négatifs. La fiabilité d'un logiciel et la validité d'une interprétation physique sont deux exigences différentes.

## Qualification distante AMD/Intel — preuves séparées

Après deux tentatives bloquées avant calcul par l’attribution inversée des fournisseurs, le workflow corrigé (commit 9c59151f2e62302f5047451ad2c5a7a20787dfe2, [run 51985422970](https://github.com/FindPrint/TLog-Research-Archive/actions/runs/51985422970)) a réussi sur deux machines distinctes : AMD EPYC 9V45 et Intel Xeon 6975P-C, identités rapportées par les invités Linux, non attestations cryptographiques du matériel. Pour chaque processeur : 6/6 empreintes du profil portable Haswell/AVX2 exactes, 134/134 tests logiciels du même R2, 19 sections scellées et théorie intacte. Les cinq sorties JSON sélectionnées (deux batteries, multi-flux et deux cas décimaux) sont identiques octet pour octet entre les deux invités. Cela ne prouve pas une identité numérique universelle sur toutes les plateformes. Le profil portable diffère de deux des six anciens octets de référence stricte ; ne pas le confondre avec la référence historique. Les quatre preuves des deux tentatives sans calcul restent intégralement conservées. Le contrôle compagnon strict [run 51985422986](https://github.com/FindPrint/TLog-Research-Archive/actions/runs/51985422986) échoue au contrôle verify ; le job du monolithe courant réussit. La cause précise de cet échec distinct n’a pas été confirmée. Ne pas présenter cet échec comme résolu.

Le workflow de qualification, limité à la branche dédiée, ne remplace pas le contrôle historique strict. Aucun résultat synthétique ni donnée humaine nouvelle ici.
