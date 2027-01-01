# S116-C — Récupération expérimentale de fluorescence (FRAP) : géométrie et temps

**Signal physique descriptif favorable à la géométrie mesurée, pas à une universalité de TLog.** Nous avons trouvé des données réelles de récupération après perturbation, avec temps et coordonnées spatiales déclarés, mais pas de vérité indépendante de diffusion ni d'identification des cultures et sessions indépendantes. La voie confirmatoire reste refusée. Les 29 champs sont conservés et testés aux longueurs admissibles, sans moyenne entre ancres ni chronologie reconstruite.

## Sources primaires et accès

- Shariful Sakib et Cécile Fradin, *Experimental and simulated FRAP for the quantitative determination of protein diffusion in helical cells*, Methods and Applications in Fluorescence 14 (2026), 045005, [DOI 10.1088/2050-6120/ae9b5b](https://doi.org/10.1088/2050-6120/ae9b5b).
- Sakib et Fradin (2026), [Replication Data, Borealis, DOI 10.5683/SP3/D7SBYN](https://doi.org/10.5683/SP3/D7SBYN), McMaster Dataverse. Le catalogue et le README déclarent CC BY-NC 4.0. Le dossier livré ne redistribue pas le ZIP source, les images, les CSV originaux, les mesures individuelles ou les scripts auteurs. Les résultats agrégés sont une réanalyse non commerciale, avec attribution. Les fichiers sont disponibles à la source.
- [Métadonnées publiques](https://borealisdata.ca/api/datasets/:persistentId/?persistentId=doi:10.5683/SP3/D7SBYN), [README de source](https://borealisdata.ca/api/access/datafile/1049412), [ZIP source](https://borealisdata.ca/api/access/datafile/1047336). Taille annoncée 1 486 482 912 octets. Il n'était pas nécessaire de transférer les ~1,5 Go de films : le serveur public supporte les requêtes HTTP 206 par plages, sans compte. Les 5 459 entrées de la table centrale ont été lues, SHA-256 `75a295d0921c95740001518ea6b503b1f29b230d398c4f8c2655a28956edd2a0`. Quatre acquisitions de la table centrale concordent exactement. Les 7 CSV pilotes, 10 tables et 120 CSV de réserve sélectionnés ont été vérifiés par taille, CRC32 et SHA-256. Le hash du ZIP entier n'a pas été calculé : ce dossier ne prétend pas avoir contrôlé les films bruts.

Le README signale des métadonnées de durée de blanchiment parfois erronées, donc nous n'inférons pas un instant de perturbation exact à une fraction de cadre. La série provient d'une seule expérience FRAP par fichier CZI (une bactérie). Le contrôle physique est un blanchiment local de fluorescence, suivi d'une récupération par transport et/ou échanges. Ce n'est pas, en soi, un ralentissement critique au voisinage d'une bifurcation.

## Protocole

Le protocole initial a été fixé après inventaire du catalogue, du README et des noms des membres ZIP, avant lecture des résultats. Un unique pilote FRAP1 a permis de fixer les colonnes, la qualification d'horloge et les coupures. L'addendum exploratoire a été enregistré avant lecture des réserves. Les autres cellules ont été choisies lexicalement, indépendamment de leurs résultats. Le pilote n'entre pas dans les analyses de transfert (toute sa condition est écartée des modèles d'extension). Aucun résultat ne justifie un seuil après coup.

Inventaire des cinq conditions : 67 bactéries AMB-1 constitutives, 82 E. coli constitutives, 63/64/64 AMB-1 à trois concentrations d'induction. Cela représente 340 fichiers CZI, mais **pas 340 cultures biologiques indépendantes**. L'indépendance expérimentale supérieure (culture/session) n'a pas été démontrée, et les données restent monocentriques.

## A. Comparaison géométrie / temps de réponse

Les 10 tables agrégées des auteurs donnent une longueur mesurée et un temps caractéristique ajusté selon deux méthodes distinctes : différence des intensités des régions blanchie/non blanchie et décroissance de l'amplitude du premier mode spatial de Fourier. Elles contiennent 339 lignes positives par méthode (81 pour E. coli malgré 82 CZI), sans identifiant de cellule explicite dans les tables. Nous n'apparions donc pas les lignes entre méthodes et ne faisons aucune statistique présumant leur indépendance. Les temps sont ajustés sur la même acquisition que la géométrie. La valeur de diffusion calculée à partir de longueur et temps ne constitue pas une vérité externe : elle n'est jamais utilisée comme cible.

Comparateurs préfixés, en logarithmes, retrait d'une condition à la fois parmi les quatre hors condition pilote : constante, loi en longueur au carré (exposant fixé à 2, intercept ajusté exclusivement aux autres conditions), puissance libre. Il y a 272 lignes retenues par méthode et quatre conditions, avec une seule condition E. coli. Ces résultats sont descriptifs, non une réplication externe.

| Méthode | MAE log constante | MAE log L² | MAE log pente libre |
|---|---:|---:|---:|
| Différence de régions | 0,723971 | **0,446940** | 0,473852 |
| Mode spatial Fourier | 0,789192 | **0,483750** | 0,513378 |

Le modèle physique simple (L^2) améliore la MAE de 38,3 % et 38,7 %. Avec une erreur pondérant chaque condition également (et non chaque cellule), les deux MAE L² sont 0,439545 et 0,467920, contre 0,699322 et 0,755628 pour la constante. Les cinq pentes descriptives par méthode varient néanmoins de 1,086 à 2,796 : la loi locale n'est pas universelle. La longueur, le type de géométrie et les conditions d'expression et d'acquisition peuvent interagir. Il ne s'agit pas de (d), et aucun indice de référence 4 n'est calculé ni déplacé.

## B. Métrologie des 29 champs sur la réserve réelle

Vingt cellules, quatre dans chacune des cinq conditions, choisies sans regarder les valeurs. Les fichiers macro-dérivés de l'expérience sont contrôlés, pas les pixels CZI originaux. Trois flux temporels ont été conservés séparément : intensité de région blanchie, de région non blanchie, et leur différence. Il s'agit de trois vues de la **même** expérience, et la différence est algébriquement dépendante. Les 20 axes temporels sont alignés entre flux ; 85–87 cadres par acquisition, cadence nominale 31,06–31,24 ms contrôlée à 1 % sur les fenêtres. Les 20 profils ont un axe spatial régulièrement espacé dans l'export et la même grille de temps ; 31–79 positions. Le signal spatial à une image fixée a été décrit séparément, sans convertir ses positions en temps ni en dimension.

Le début post-perturbation est conservateur : indice du cadre de blanchiment + 1 en indexation Python, pour exclure toute ambiguïté de cadre. Les tailles fixes 32, 64, 128 correspondent ici à des durées d'environ 1,0 s, 2,0 s et 4,0 s ; les dernières ne sont pas disponibles. Pas de normalisation préalable sur le suffixe, pas de choix de fenêtre à partir du résultat futur.
 
| Contrôle | Résultat |
|---|---:|
| Demandes (20 cellules × 3 flux × 3 tailles) | 180 |
| 128 points absents | 60/60 |
| Batteries soumises au noyau F3 aux tailles 32, 64 | 120 |
| 32 points refusés par préqualification F3 | 60/60 |
| 64 points disponibles descriptivement | 60/60 |
| Entrées du registre 29 × appels | 3 480 |
| Statut AVAILABLE_POINT | 1 506 |
| Statut AVAILABLE_CATEGORY | 60 |
| Statut NON_ESTIMABLE | 174 |
| Statut REFUSED_PREFLIGHT | 1 740 |
| Comparaisons 32→64 des 29 champs qualifiables | 0/1 740 |

Même un axe régulier n'implique donc pas que le noyau puisse estimer les grandeurs à l'échelle désirée. MaxLyapunov est non estimable dans les 60 batteries à 64 points. Les résultats bruts sont préservés individuellement dans la dérivation privée ; seuls les effectifs et statuts par champ, classe et flux sont publics. Les refus ne deviennent pas des zéros. Aucun TLog de signe, aucune moyenne entre ancres, aucune relation de causalité ou signature de cascades n'est déduite.

C1 est décrit par l'étendue de chaque flux (non une preuve de confinement) ; C2, C3, C5 et C6 via leurs 29 champs typés comme précédemment ; C4 est décrit via lag-1 et l'expérience de récupération, sans l'assimiler à une relaxation stationnaire ou une preuve CSD. C7 est refusé car la phase post-blanchiment non stationnaire ne possède pas de nul adapté qualifié ; C8 conserve la cadence source, les limites 32/128, les divergences de support et l'absence de résolution optique indépendante. Les scores d'une géométrie spatiale ne sont pas convertis en scores de dynamique temporelle. Aucune cible indépendante ne permet de prédire un événement ou une récupération sur réserve.

## Conclusion et règle d'arrêt

Le résultat utile est l'intérêt d'une mesure géométrique physique indépendante en **nature** du temps ajusté, même quand elle partage l'instrument : elle transfère mieux que la seule constante. Les transformations et contraintes de l'instrument comptent. Il est injustifié de présenter ces expériences comme une validation de TLog, de (d_c=4), ou comme une victoire ou défaite des 29 champs face au CSD. Elles précisent au contraire les conditions nécessaires pour les départager. Ne pas acheter davantage de données ni augmenter le nombre de fenêtres artificiellement.

Une future acquisition doit fournir cultures/sessions indépendantes déclarées, plusieurs échelles de perturbations, résolution certifiée, au moins 128 cadres réguliers avant/après avec temps exact de perturbation, et mesure indépendante de diffusion (par exemple technique de transport calibrée, non dérivée de la même récupération). C'est la voie de qualification expérimentale la plus importante.

## Reproduction

Le script original `fetch_members.py` récupère les membres de la source publique versionnée (HTTP Range et CRC, pas de téléchargement des films). Il faut conserver les sources localement, en respectant CC BY-NC. `analyze.py` et `profile_audit.py` ont chacun donné des sorties exactement identiques après deuxième exécution, y compris la dérivation privée. Noyau gelé V3.5.0, SHA256 `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be`. Les comparateurs n'utilisent aucun coefficient TLog historique. Python, NumPy, SciPy et dépendances du noyau.

```sh
python fetch_members.py source/tables --mode tables
python fetch_members.py source/pilot --mode pilot
python fetch_members.py source/reserve --mode reserve
python analyze.py source/tables --out aggregate.replayed.json
python profile_audit.py source/reserve /path/TLog_V3_5_0_Universel_Candidate.py --out profile.replayed.json --private private.replayed.json
cmp aggregate.json aggregate.replayed.json
cmp profile_results.json profile.replayed.json
sha256sum -c SHA256SUMS
```
