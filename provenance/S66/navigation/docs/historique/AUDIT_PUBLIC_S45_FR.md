# Audit du dépôt public TLog — accessibilité et reproductibilité

**État vérifié le 24 décembre 2026, commit public `662cdcced6a635bccededb4d3aa6573d87df2c5d`.** [Dépôt](https://github.com/FindPrint/TLog-Research-Archive) — l'audit est en lecture seule : aucun fichier GitHub n'a été modifié. Ce document recommande une réorganisation et une extension du périmètre public, pas une publication automatique.

## 1. Pourquoi certaines données individuelles ne sont pas publiées

L'expression « données privées » était trop générale. Les mesures d'origine de plusieurs études réelles sont **déjà publiquement accessibles chez leurs producteurs**. L'exclusion du dépôt TLog vise principalement les copies de signaux tiers, les caractéristiques et les prédictions par personne, les identifiants ou partitions nominatifs et ce qui permettrait des liaisons inutiles entre jeux. Une licence de données n'est pas automatiquement un consentement à toute nouvelle utilisation de données humaines ni une garantie d'anonymisation. Une donnée pseudonymisée n'est pas automatiquement anonyme. La prudence devrait être proportionnée, et non empêcher toute réplication.

| Source | Situation vérifiée | Action proposée |
|---|---|---|
| Lendt (S43), [Zenodo v1.0.0](https://zenodo.org/records/17629131), DOI 10.5281/zenodo.17629131 | CC BY 4.0; version effectivement utilisée: [miroir harmonisé](https://huggingface.co/datasets/josefheidler/har_gait_adults_2023-lendt), également CC BY 4.0. Ce miroir n'est pas le fichier primaire à l'octet près; filtrage upstream à 20 Hz et côté dominant inféré. | Publier provenance, révision, filtres, attributions, scripts d'acquisition et de transformation; examiner les dérivés par personne au cas par cas. |
| Camargo (S44), [partie 1](https://data.mendeley.com/datasets/fcgm3chfff/2), [partie 2](https://data.mendeley.com/datasets/k9kvm5tn3f/2), [partie 3](https://data.mendeley.com/datasets/jj3r5f9pnf/2) | CC BY 4.0. [Miroir harmonisé réellement utilisé](https://huggingface.co/datasets/aicognition/mrsd-exo-ankle), révision 28cd14a6e123c8eb8bfb47c5ef01ba29e55bd402, CC BY 4.0. Démographies présentes dans le data card; pas de nécessité de les enrichir avec des prédictions individualisées. | Même contrat; référence externe et réplique de cadence documentées, sans amalgamer données harmonisées et originales. |
| Katmah (S45), [PhysioNet 1.0.0](https://physionet.org/content/multimodal-gait-dataset/1.0.0/), DOI 10.13026/r0ea-7161 | CC BY 4.0. Les auteurs décrivent un ensemble anonymisé et une diffusion publique approuvée. Les mesures publiques de référence sont récupérables. | Lien et acquisition versionnée, empreintes; agrégats et prédictions dérivées contrôlées; inutile de dupliquer les volumineux signaux si on les obtient identiquement. |
| Wayne (S45), [PhysioNet Tai Chi 1.0.2](https://physionet.org/content/taichidb/1.0.2/), DOI 10.13026/gq9q-rr81, [licence](https://physionet.org/content/taichidb/view-license/1.0.2/) | Open Data Commons Attribution v1.0. La licence de base de données autorise le partage avec attribution, mais ne couvre pas nécessairement tous les droits sur les contenus individuels. | Rejeu local sans réentraînement, source et licence précises, publication des dérivés après examen. Le pilote expurgé conserve son protocole original en privé. |

La [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr) autorise le partage et l'adaptation sous ses conditions (attribution, lien licence, indication des modifications) ; d'autres droits, notamment vie privée et droits de la personnalité, peuvent s'appliquer. L'ODC-By a un périmètre propre aux bases. Il n'existe donc **aucune interdiction générale constatée** de rendre accessibles les enregistrements de ces quatre sources, mais une autorisation de redistribution globale et sans condition de tous les dérivés n'est pas démontrée. Pour certaines sources historiques, même la licence spécifique des données reste à confirmer : exemple S28 Inria Tyrex, où la [source](https://tyrex.inria.fr/mobile/benchmarks-attitude/) a été documentée mais le protocole indique que la licence CeCILL du projet ne prouve pas à elle seule la licence de chaque fichier de mesures.

L'objectif est **un registre par source et par artefact**, indiquant : source publique directe, accessible à l'origine, dérivé publiable, à expurger, sous accès contrôlé, ou redistribution non vérifiée. Pour une donnée publique non copiée, le lecteur doit pouvoir retrouver exactement la version, le mode d'acquisition, les hashes et les transformations. Les principes [FAIR](https://doi.org/10.1038/sdata.2016.18) distinguent accessibilité et ouverture sans restriction; ils autorisent des mécanismes d'accès lorsque nécessaires. Il ne faut pas utiliser cette distinction pour cacher les données synthétiques ou les échecs.

## 2. Ce qui est effectivement public — comparaison quantitative

Le HEAD distant est identique à celui du clone vérifié. `python verify_publication.py` passe : **74 fichiers référencés**, 5 545 membres de preuves dans 30 ZIP, chacun avec manifeste interne (30 signatures supplémentaires, 5 575 membres ZIP en tout). La racine contient 75 fichiers suivis, manifeste externe compris, environ 172 Mio, 10 Python, 17 Markdown et 30 ZIP (les fichiers eux-mêmes ne sont pas les seuls objets scientifiques).

L'archive privée S45 contient **14 482 entrées de niveau principal** (14 481 empreintes + le manifeste). Elle est distincte des archives publiques. Comparaison SHA-256 de chaque entrée de niveau principal de l'archive privée à tous les fichiers racine et membres des ZIP publics, en normalisant aussi le préfixe historique S37_archive :

- 4 271 entrées privées concordent par nom normalisé et hash.
- 4 461 entrées privées ont un contenu identique retrouvé quelque part dans la sélection publique, soit 4 146 hashes uniques sur 14 097 privés distincts.
- 10 021 entrées privées n'ont pas de correspondance **binaire directe** retrouvée.

**Attention : ce dernier nombre n'est pas celui des données « cachées » ou des éléments scientifiquement inaccessibles.** Des doublons, traces d'exécution, agrégations, copies publiques expurgées, versions des manifestes et archives historiques encapsulées contiennent des contenus équivalents sous d'autres formes ; cette comparaison ne décompresse pas les anciens blobs de monolithe historique. Le tableau JSON joint rend le calcul transparent. Pas d'inspection ni de diffusion des lignes de personnes.

| Campagne/branche | Entrées privées | SHA retrouvé quelque part en public | Sans concordance binaire directe |
|---|---:|---:|---:|
| S43 | 1 081 | 1 015 | 66 |
| S44 | 1 065 | 989 | 76 |
| S45 (répertoires de recherche) | 3 751 | 598 | 3 153 |
| S45 relations synthétiques | 2 925 | 43 | 2 882 |
| S45 C4 conditionnel | 308 | 299 | 9 |
| S45 réel | 280 | 49 | 231 |

Les **2 880 fragments JSON synthétiques de S45-R**, représentant 9,43 Mo non compressés, manquent en tant que fichiers séparés. Toutefois calibration.json, donors.json, held_results.json, results_summary.json, code et agrégats sont déjà publics. Ouvrir ces fragments ainsi que leurs empreintes exactes serait utile et licite après une vérification automatique qu'ils ne contiennent aucune donnée tierce ou secret.

Le premier repérage a identifié **3 849 fichiers de résultats potentiellement publiables** (184,8 Mo non compressés) dans huit branches explicitement décrites comme synthétiques, dont 2 880 S45-R et résultats de S27 contradictions, S32 garde/borné, S33 stress, S34/S37 natif, S31 relationnel. Ce n'est pas une whitelist définitive ; il faut inspecter leur contenu et leur provenance avant publication. Sept des branches historiques ont les rapports qui confirment la génération synthétique. Le simple libellé « non-whitelisted » ne définit pas une restriction de droits. Les entrées réelles sont comptées par catégorie, jamais listées par participant.

### Ce qui devrait être rendu public, en priorité

1. Toutes les données synthétiques et leurs graines, tirages, prédictions ligne à ligne, seuils gelés, ablations, résultats négatifs et échecs, support et qualification.
2. Les scripts originaux d'expériences, variantes, amendements, tests logiciels, retours d'erreur expurgés des chemins locaux et secrets, manifestes de gel/rejeu et environnement exact. Ne pas omettre un protocole parce qu'il échoue ou un résultat parce qu'il est défavorable.
3. Les formats de résultats interprétables sans télécharger une archive complète ; dictionnaires de champs, unités, identifiants de groupes synthétiques et statut d'estimabilité.
4. Les paramètres de modèle et instructions de reconstruction. Les fichiers pickle/joblib peuvent contenir des objets d'exécution et parfois des données apprises : préfèrer les coefficients explicites ou un réentraînement déterministe, et, si un binaire est nécessaire, limiter son exécution, fournir son hash et les instructions de sécurité. Le choix n'est pas « cacher le modèle ».
5. Pour les bancs réels : tables agrégées de risque, performance, incertitudes, effectifs, résultats par strates suffisamment larges, téléchargement contrôlé et splits reproductibles. Étudier le partage de prédictions/dérivés individuels pour lesquels licence, minimisation et risques de liaison sont réellement vérifiés. Il n'est pas nécessaire de republier le signal brut déjà chez l'auteur pour la science.

### Ce qui reste distinct ou non publié

- Archive exhaustive historique et copies redondantes, fichiers de restauration privés et anciens monolithes embarquant des sources ou données mixtes ; une redistribution globale « tout le ZIP » sans audit n'est pas recommandée.
- Mesures humaines/licence incertaine, résultats individuels dérivés sans audit, identifiants de liaison, secrets, journaux de chemins locaux, données non nécessaires. Les originaux sont préservés dans l'archive et les analyses négatives publiques. Pour les sources déjà ouvertes, expliciter la différence entre **non recopié sur GitHub** et **non accessible au public**.

## 3. Reproductibilité : points solides et défauts observés

Deux contrôles de science et deux contrôles logiciels ont été exécutés dans un dossier isolé à partir du clone public :

- Reproduction du banc mathématique S45 `c4_exact.py` : fichier JSON public identique SHA-256 8370d0ab62fd1d5be0bd31a6365bc67c425096d7d563a58e9939690403b167dc.
- Rejeu des 192 panneaux Blackbox de valeurs de substitution déjà publiées : identiques, SHA 1b90af141ccc35fb770671743b81a2aacb2d25fbe82931008ede4c8d0bbd4b16. Cela reproduit la calibration conditionnellement à ces tableaux, **pas** la génération des substituts ni l'efficacité universelle.
- Universel V2.6.1 `--verify` passe, intégrité des thèmes/sections. Blackbox V7.1 `--selftest` 9/9 réussis.
- `S45/real/prepare_public_replay.py` régénère les 13 empreintes du protocole public. Cela ne reproduit ni les données réelles ni l'original privé. Les expériences réelles et le calcul synthétique long n'ont pas été relancés dans cet audit. La distinction doit être visible.

Problèmes constatés :

- Aucune arborescence de travail scientifique lisible : 75 fichiers au niveau racine. Le README est devenu un historique append-only. Son lien principal pointerait encore vers le dossier S37 (301 références), alors que S45 en a 516.
- Aucune licence de code explicite, CITATION.cff, citation par version, tags, CI, requirements/lock installable, index d'expériences, CONTRIBUTING, changelog ou guide de démarrage reproductible. Les versions et dépendances observées sont toutefois conservées dans des JSON des archives. Selon [GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository), un code visible publiquement n'est pas automatiquement open source. L'auteur doit choisir les licences du code et du texte théorique séparément. Ne pas relicencier les sources tierces.
- `verify_publication.py` vérifie les fichiers inscrits et leurs ZIP, pas les fichiers non référencés ; ses assertions peuvent être désactivées via Python -O et file_digest demande Python ≥3.11. Remplacer les assert par erreurs explicites, vérifier le périmètre exact y compris fichiers inattendus et distinguer contenu et manifeste. Un hash auto-déclaré ne certifie ni l'auteur ni la validité scientifique.
- Extraire plusieurs ZIP S45 dans un même dossier écrase leur manifeste générique MANIFEST_PUBLIC.sha256. Le README de S45 relations demande MANIFEST.sha256, non fourni sous ce nom dans la copie publique. Des scripts cherchent en outre `S44_recovered/`, `S45/universal/` et `S45/blackbox/`; les sources existent mais il faut les replacer à la main. Il faut un script d'installation de l'espace de rejeu qui valide avant extraction, conserve le manifeste de chaque archive et construit les chemins de manière déterministe. Pas besoin de modifier les pièces originales gelées pour cette couche d'interface.
- Les protocoles et annexes cumulatifs contiennent plusieurs versions redondantes et parfois des chemins de calcul locaux; leur valeur historique est réelle, mais l'affichage en première page est insuffisant. Les données synthétiques et les résultats par groupe ne sont pas un substitut à un guide établissant exactement le lien avec le protocole et le moteur de calcul.

## 4. Réorganisation proposée : une version lisible et vérifiable, sans effacer le passé

Ne jamais réécrire l'historique Git, renommer des pièces gelées sans table de migration ou fusionner le monolithe et les campagnes. Créer une **branche de restructuration** et faire un contrôle avant merge. Conserver tous les commits existants, fichiers et liens historiques ; au besoin les déplacer par copie/version et conserver les liens anciens. Ajouter un index qui réfère aux fichiers tels qu'ils se trouvent aujourd'hui, puis migrer progressivement.

```text
README.md                    # démarrage FR et lien EN, statut scientifique
README.en.md
CITATION.cff                 # auteur, version, date, DOI éventuel
LICENSE                      # choix explicite de l'auteur
DATA_AVAILABILITY.md         # ce qui est ouvert et comment accéder au reste
ATTRIBUTIONS.md              # licences et producteurs
CHANGELOG.md
docs/                        # théorie inchangée, guide C1–C4/29, glossaire
tools/                       # deux monolithes autonomes + empreintes, versions
experiments/
  INDEX.csv                  # depuis F01 jusqu'à S45, protocole, moteur, résultats
  S45/README.md              # navigation, pas de copie massive inutile
  S45/ARTIFACTS.json         # liens, taille, SHA, licence, accès, niveau de preuve
data/
  DATA_SOURCES.csv           # DOI/version/URL/hash/licence/transformations
  dictionary.json            # unités et statuts; pas de données personnelles
reproduce/
  bootstrap.py               # vérification, extraction isolée, reconstruction
  requirements.lock          # environnement gelé et version Python
  verify_integrity.py
  run_smoke.py
  run_campaign.py
tests/                       # tests logiciels et mini-bancs connus
.github/workflows/           # tests rapides et contrôle d'intégrité CI
```

Les deux .py demeurent autonomes, non découpés. Les historiques volumineux peuvent rester en ZIP et devenir des **GitHub Releases** versionnées ou des dépôts de données à DOI (p. ex. Zenodo si choisi). GitHub avertit au-delà de 50 Mio et interdit les blobs Git >100 Mio ([documentation officielle](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)); le dépôt doit rester léger, non surcharger Git LFS ou créer des frais sans accord. L'archive historique privée entière de 627 Mo ne doit pas être copiée indistinctement; fabriquer une archive **publique cumulative complète dans son périmètre** contenant toutes pièces redistribuables, distincte de la copie privée intégrale. Mettre une licence/attribution et un manifeste sur chaque release.

### Critères scientifiques avant de déclarer le dépôt reproductible

| Niveau | Test vérifiable |
|---|---|
| Intégrité | SHA, CRC, taille et liste exacte attendue, pas de membre imprévu. |
| Reproduction logicielle | Environnement neuf, dépendances et versions exactes, commandes CLI, tests de garde. |
| Rejeu synthétique | File-source identifié, protocole scellé, seeds et partitions intactes, reprise contrôlée, sorties identiques ou tolérance documentée. |
| Rejeu réel | Sources autorisées et vérifiées, acquisition automatisée/metadata, splits, traitement, modèles et métriques reproduits; sinon statut non exécuté, source inaccessible ou accès requis. |
| Validation scientifique | Critères ex ante, effectifs indépendants, incertitude, baselines, faux positifs/pouvoir, résultats négatifs, distinction exploratoire/confirmatoire. Aucun label de régime, gain ou nouvelle classe ne vient automatiquement d'un test logiciel. |

## 5. Proposition d'ordre de travail

**S45-PUBLIC — assainissement avant S46** : je recommande de prioriser les preuves plutôt qu'ajouter une campagne. 
1. Inventaire fichier par fichier par provenance, décision de redistribution explicite. Publier d'abord les 2 880 shards synthétiques relations et les résultats synthétiques historiques identifiés après scan (pas d'accès à des données individuelles nécessaire). Préserver la version privée; mettre à jour le manifeste public et le registre d'exclusions avec catégories distinctes.
2. Produire un squelette de dépôt + README FR/EN, index machine-readable des 45 campagnes depuis l'historique effectivement disponible, section « résultat négatif » et niveau de preuve. Exposer le dernier état sans chercher entre 30 ZIP.
3. Automatiser téléchargement des sources éligibles avec vérification de hash et version, mise en place des monolithes, extraction isolée et reproduction par commandes; restaurer et documenter les chemins historiques plutôt que modifier la preuve. Ajouter tests CI rapides, commande de rejeu long manuel, rapport code/environnement/hash.
4. Fixer licences et citation avec l'auteur. Attribuer distinctement théorie, code original et données tierces. Créer tags/releases et éventuellement DOI, sous réserve du choix de licence et de diffusion.
5. Contrôle par clone neuf, public, avec un tiers indépendant : tests rapides puis une campagne synthétique complète et un banc réel dont les sources sont accessibles. Publier une matrice « exécuté / exact / tolérance / bloqué / non exécuté ». 
6. Ensuite seulement S46 : correction des nuls périodiques, qualification locale de Levina–Bickel et réplication ciblée IMU de C4 sur sources indépendantes. Ne pas générer de nouvelle classe avant preuve.

Cette étape ne propose pas que le projet devienne automatiquement une théorie validée. Elle rend les résultats examinables, citables, falsifiables et reproductibles par d'autres, y compris lorsque les conclusions sont négatives.
