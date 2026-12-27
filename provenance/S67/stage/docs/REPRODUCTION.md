# Reproduction — trois niveaux d'accès
1. [Outil seul](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/v3.2.4-candidate) : kit de démarrage léger, aucun téléchargement de campagne nécessaire; les autotests valident les contrats logiciels.
2. [Jalon historique S66](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/archive-s66-2026-12-27) : sélection publique complète à ce commit, manifeste et rapport. La procédure historique ci-dessous s'applique à ses chemins originaux.
3. Rejeu scientifique : consulter le contrat de chaque expérience dans [INDEX.csv](../experiments/INDEX.csv), les sources/versions et les exclusions; une recette absente ou une source individuelle inaccessible n'est pas une preuve manquante à inventer. Les rejets, les échecs de portabilité et les limites d'échantillon sont conservés. Une répétition des mêmes graines n'est pas une réplication indépendante.
**S67 consolide les preuves, sans modifier la formule ni exécuter le futur protocole.**

## Procédures historiques préservées

# Reproduction / Reproducibility

## Les niveaux de preuve

| Niveau | Question | Procédure |
|---|---|---|
| Intégrité | Les octets correspondent-ils aux fichiers publiés ? | Manifestes, CRC, hashes |
| Logiciel | L'outil respecte-t-il les contrats testés ? | CLI, tests, vérifications ciblées |
| Rejeu numérique | Les mêmes entrées et paramètres rendent-ils les sorties attendues ? | Scripts de campagne et environnement correspondant |
| Réplication scientifique | Le résultat tient-il sur de nouvelles familles, participants ou instruments ? | Protocole scellé, estimation et validation indépendante |

Ne pas assimiler un niveau au suivant.

## Démarrage reproductible

Voir [les deux démarrages rapides](../README.md) ([English](../README.en.md)) et [les versions exactes](MONOLITHES.md).

Le nouveau point d'entrée standard-library est `reproduce/reproduce.py`. Il fournit une vérification de la publication et une préparation locale dans un répertoire distinct :

```sh
python reproduce/reproduce.py verify
python reproduce/reproduce.py prepare --work-dir /tmp/tlog-s45-work
python reproduce/reproduce.py smoke --work-dir /tmp/tlog-s45-work
```

Le [guide technique du rejeu](../reproduce/README.md), les [dépendances cibles](../reproduce/requirements.txt) et [versions observées](../reproduce/requirements-observed.txt) décrivent les commandes et leur périmètre. Le test rapide comprend trois rejeux ciblés (C4 mathématique, relations analytiques, et 192 panneaux Blackbox archivés), les tests rapides Universel et Blackbox et un banc synthétique rapide neuf ; il ne couvre pas toute la réserve scientifique. Les versions de dépendances ne constituent pas à elles seules une garantie de reproductibilité bit à bit sur toutes les plateformes.

Les vérifications historiques restent disponibles dans [verify_publication.py](../verify_publication.py). Elles ne sont pas interchangeables avec un rejeu des expériences ni avec une acquisition des données humaines. Pour les changements de manifestes, consulter les audits de publication et le [journal](../CHANGELOG.md).

## Rejouer une campagne

1. Sélectionner la campagne dans [l'index](../experiments/README.md), ou dans son [CSV](../experiments/INDEX.csv).
2. Vérifier les octets de l'archive publique, extraire dans un dossier de travail séparé et consulter le rapport, le protocole et la recette de reproduction à l'intérieur.
3. Installer l'environnement requis par le banc (versions Python, bibliothèques, dépendances ou compilateur, paramètres, graines). Documenter les différences de machine et de plateforme.
4. Si des entrées sont absentes de la sélection publique, les reconstruire à partir du générateur original ou récupérer la version requise auprès des producteurs selon leurs conditions. Ne pas exécuter les fichiers externes non inspectés.
5. Rejouer d'abord les contrôles ciblés documentés, puis les expériences complètes. Ne pas substituer un calcul réduit au banc complet sans le signaler.
6. Comparer les fichiers attendus et les métriques ; distinguer parité exacte et écart tolérable. Conserver les échecs ainsi que le nombre d'unités indépendantes, le budget, et les écarts d'environnement.

La publication est une sélection et non la sauvegarde privée exhaustive. Certaines recettes historiques utilisent des fichiers ou dossiers qui ne sont pas publics. Une procédure ne doit pas être déclarée autonome tant que les entrées, dépendances, références et sorties nécessaires ne sont pas disponibles et vérifiées. Ne pas qualifier de « non reproductible » un banc indisponible avant d'établir la cause; préciser l'obstacle et le niveau effectivement vérifié. Le rejeu des expériences réelles dépend de l'acquisition autorisée des données originales et n'est pas implicitement exécuté par une commande de test logiciel.

## S46 / V3.0

Reproduire les contrats logiciels avec `python TLog_V3_0_Universel.py --verify`, `--selftest-unified`, `--selftest-all`. Le bootstrap S45 demeure figé, distinct des campagnes S46. Les nouvelles preuves S46 contiennent leurs scripts et protocoles; les résultats privés et données individuelles tierces ne sont pas dans la sélection. Les bibliothèques supplémentaires de la compatibilité historique sont facultatives et listées par `--doctor`.

S47 : voir [Guide V3.0.1](../GUIDE_V3_0_1_FR.md), [rapport](../README_S47.md) et protocoles internes aux ZIPs. Pour reproduire les campagnes S47 dans une arborescence extraite, créer parent46/ à côté de S47/ et copier V3.0 original (SHA c8f2169...b9df) en parent46/TLog_V3_0_Universel.py. La CI historique reste exacte ; un job indépendant qualifie l'outil actif. Les données humaines doivent être reacquises en privé auprès du producteur.

S48 : consulter [rapport](../README_S48.md), les guides internes et les manifestes publics. Le contrôle strict historique S45 est inchangé. L’audit S48 compare également les flottants continus sous tolérance diagnostique distincte ; ne pas l’utiliser pour remplacer la vérification octet par octet.

S49 : [rapport](../README_S49.md), protocoles et scripts dans les archives S49. Le NPZ synthétique HELD est transporté en quatre parties ; extraire les archives dans le même répertoire, vérifier parts.sha256 et reconstituer avec RECONSTRUIRE.py. Les contrôles stricts existants n’ont pas changé.

S50 : [rapport](../README_S50.md) et sept archives de preuves, expériences distinctes du monolithe. Rejeux ciblés ou complets comme indiqués dans chaque rapport. Aucun changement des contrôles historiques stricts.
