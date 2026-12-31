# TLog V2.5.4 – qualification d'observation et support avant analyse

Auteur de la théorie : TagPrint / Zackary Drasse-Ménard. Révision strictement logicielle. Aucun nouvel estimateur, classe, seuil scientifique ou changement de formule T_log.

## Livraison et compatibilité

- Outil universel unique : TLog_V2_5_4_Pipeline_Universel.py (1 003 882 octets), SHA-256 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67.
- Parent exact V2.5.3 : fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2.
- Dix sections scellées, dont nouvelle section 02A QUALIFICATION_OBSERVATION_SUPPORT. Les sections numériques 02–06, extensions 07A et compatibilité 07B sont **identiques à l'octet près**. 07B : 684 994 octets, SHA 9ebde60aecd44472eea59863052e5b3495519516d7e859d53ca6dbe7e121d5f3. Les deux textes théoriques et le registre des 29 champs sont préservés. Trois fonctions anciennes d'interface/manifeste modifiées; 126/129 définitions anciennes identiques en AST. Aucun chargeur de source dynamique, archive d'expériences ou données intégré dans l'outil.
- Les fonctions d'API historiques load_series, _load_table, axe_externe et estimator_battery restent inchangées. CLI **native stricte par défaut** : cette politique rend visibles les ambiguïtés au lieu de compacter. L'ancienne CLI native est explicitement accessible via --input-policy legacy ; ses options scientifiques/numériques restent utilisables, mais ses défauts historiques d'ingestion demeurent. Les nouvelles options de qualification exigent la politique strict. La CLI historique --pipeline est une branche à part, exacte ; elle ne bénéficie pas automatiquement de la nouvelle qualification native.

## Politique stricte

CSV UTF-8 avec en-tête détecté uniquement sans ambiguïté (première rangée uniformément numérique ou uniformément noms de colonnes). Forcer --csv-header yes/no si nécessaire. Noms uniques après retrait des blancs, colonnes rectangulaires ; rangées physiques entièrement vides/blanches, multilignes ambiguës et CSV mal formés refusés avec contexte de ligne. Si plusieurs colonnes signal subsistent, sélectionner --column. Les cellules explicites vides (y compris ""), NA, NaN et null sont conservées comme NaN ; le calcul est refusé sans compactage et le rapport indique les coordonnées originales de la cellule. Inf est non fini et refusé. NPY numérique réel sans pickle, JSON 1D/2D rectangulaire et TXT rectangulaire sont également contrôlés. Les fichiers binaires/JSON ont des indices de lignes de tableau, pas de numéros de lignes physiques fictifs.

Trace : SHA-256 du fichier brut et nombre d'octets, ordre d'entrée, indices originaux, lignes physiques CSV/TXT, hash des cellules CSV décodées (distinct du hash brut), colonnes sélectionnées, SHA du tableau float64 little-endian + forme. Aucun tri/compactage par la qualification. Les coordonnées d'axe sont conservées dans le rapport avec leur colonne source ; les sorties ne peuvent écraser l'entrée en politique stricte. Les formats et unités non déclarés ne sont pas inférés.

### Sémantiques d'axe

- Absence de déclaration : lecture descriptive ordonnée, aucune chronologie ni temps physique affirmés.
- index : index ordinal explicite, non temps physique. Sans colonne, utilise l'index des rangées original explicitement demandé.
- time : colonne explicite, unité et provenance d'horloge déclarées. Format numeric : soustraction de l'origine en Decimal avant conversion des offsets relatifs en float, pour éviter l'écrasement des pas ns d'un epoch entier >2^53. Les JSON décimaux sont lus en Decimal ; des flottants NPY peuvent déjà avoir perdu de la précision en amont. Une source telle qu'un numérique ambigu, horodatage non fini, doublon, ordre non croissant ou grille irrégulière est refusée ; aucune interpolation ou tri. ISO8601 exige séparateur T, fuseau Z ou ±HH:MM, au maximum six décimales (pas de troncature silencieuse) et unité s. La valeur attendue du pas, si fournie, est contrôlée ; sinon médiane des pas observés, ce qui ne détecte pas un sous-échantillonnage uniformément espacé. Tolérance relative 1e-6 par défaut, règle de régularité explicite. Limite de gap supplémentaire facultative dans l'unité déclarée. La provenance d'horloge et l'unité sont déclaratives, non authentifiées ; pas de vérification indépendante de synchronisation ni de comparabilité physique. Le rapport déclare seulement une grille temporelle compatible, jamais une qualification physique.
- external_control : distinct du temps, égalités de contrôle acceptables. Le mode axe ne trie ni compacte en ingestion ; le scan natif historique peut trier une copie du contrôle (et ses flux associés) ou traiter les ties dans son calcul ; ce n'est pas une chronologie. Contrôle constant refusé par la qualification. La résolution scalaire --resolution s'adresse à une série univariée, pas à des flux multivariés d'unités possiblement différentes.
- point_cloud : nuage non chronologique. Unités déclarées mélangées refusées en strict car distances brutes non qualifiées ; le mode legacy reste disponible. Pour axes externes, des unités mixtes sont visibles comme métadonnées, comparabilité physique non établie. Unités absentes explicitement null ; pas de conversion automatique. Aucune validation d'un vocabulaire d'unités physiques ou d'un instrument.

### Exemples CLI

~~~sh
python TLog_V2_5_4_Pipeline_Universel.py --verify
python TLog_V2_5_4_Pipeline_Universel.py --help
python TLog_V2_5_4_Pipeline_Universel.py --mode voie1 --input flux.csv --column signal --axis-kind index --audit-output provenance.json
python TLog_V2_5_4_Pipeline_Universel.py --qualify --mode voie1 --input flux.csv --column signal --axis-kind time --axis-column timestamp --axis-format numeric --axis-unit ns --clock-provenance acquisition-declaree --expected-step 1 --gap-limit 1 --output qualification.json --support-output support.json
python TLog_V2_5_4_Pipeline_Universel.py --mode axe --input flux.csv --control controle --axis-kind external_control --audit-output provenance.json
python TLog_V2_5_4_Pipeline_Universel.py --mode voie1 --input flux.csv --column signal --input-policy legacy
~~~

--qualify seul ne lance aucune estimation ; --support-output est une demande explicite de batterie 29 et de support (seulement série 1D), sauf refus. En analyse, --audit-output est un fichier séparé, --support-output réutilise les valeurs complètes de la Voie2 si présentes, sinon calcule une batterie distincte. En cas de refus strict, produit rapport JSON d'échec (sortie spécifiée ou stdout) et code 2 ; aucun résultat scientifique partiel. Une qualification déclarative réussie ne garantit pas qu'un estimateur puisse être calculé ni qu'il soit valide physiquement. L'ancienne CLI explicite legacy conserve ses sorties dans les cas valides et ses anciens comportements pour les rangées vides. Ne pas confondre les flags scientifiques existants --strict (budget Monte Carlo/IAAFT) et --input-policy strict (contrat d'ingestion).

## API et contrat de support

qualify_observation(path, mode=..., column=..., control=..., axis_kind=..., axis_column=..., axis_format=..., axis_unit=..., clock_provenance=..., axis_tolerance=..., gap_limit=..., expected_step=..., resolution=..., csv_header=..., column_units=...) retourne values, labels et report. En cas de parse refusé values peut être absent/None ; en cas de cellules explicites manquantes dans une série parsée, le tableau retient NaN et la trace originale ; ne jamais donner directement un tableau refusé à un estimateur.

observation_support_metadata(x, resolution=..., d2_method="A2", battery=None, preflight_allowed=True, cadence_metadata=None) retourne 29 entrées : valeur, classe, rôle, état, n nominal, n fini, contrat descriptif source S27, support connu, intervalle et taille indépendante (null si non établis). Le paramètre battery est destiné aux sorties de la batterie déjà calculée sur la même observation ; il ne sert pas à authentifier une valeur externe. Le contrat ne prétend pas observer dynamiquement les variables locales. Les prétraitements natifs déterministes (m, tau, vecteurs admissibles théoriques, caps et candidats de fenêtre) sont réévalués et identifiés comme tels, le fit spectral est réévalué par son helper natif pour n_points_fit ; les nombres de paires, échelles retenues, groupes/voisinages retenus non exportés restent inconnus. Les comptes candidats ne sont pas des comptes d'unités indépendantes. Par champ, n_eff_independent reste null. Diagnostic ESS d'entrée = fonction historique d'autocorrélation, sans substitution au n théorique. Les métadonnées de cadence ne modifient pas les estimateurs natifs. Si la qualification/Voie2 bloque une série pourtant assez longue pour la batterie seule, preflight_allowed=False explicite le refus externe.

## Vérifications exécutées

- Source exacte V2.5.4, sections indépendantes 02A et anciennes 07A/07B, les deux textes, 29 champs ; tamper de 02A détecté sans affecter 07B. Reconstruction déterministe --check identique.
- Audit API 21 fixtures, réussi ; contrôle strict/legacy Voie1 et axe avec égalités contrôle : sorties égales à V2.5.3 hors version/durée. Epoch nanosecondes exact, ISO trop précis/naïf refusés, cellules explicites présentes sans compaction, doublons d'en-tête, blanc physique, ragged/malformé, résolution, série constante/courte et temps irrégulier. Cloud unités mixtes refusé, contrôle externe unités mixtes descriptif. Support29 valeurs égales à la batterie native.
- S8, S10, S11 : 3 sorties identiques au parent à l'octet près.
- Compatibilité v6.2 : 24/24 itérations pour chacun des quatre chemins (référence séquentielle, candidat séquentiel, 2 processus Linux fork et 2 processus spawn forcé) ; empreinte scientifique ac8cfc9f… commune et réel score 0,533062. Horizons walk-forward 1/3 égaux, branche chargée paresseusement, cellule historique mutable et versions isolées.
- CLI réelle --pipeline mode fast, workers=2 sur la fixture historique : code 0, contenu scientifique du master identique à V2.5.3 hors métadonnées de mémoire disponibles/plafonds, 18 hashes auxiliaires JSON/CSV identiques. Fast 12 itérations sous seuil20 pour pool ; fork/spawn réellement testés dans un banc séparé.
- Point d’entrée final --selftest-all : code retour 0, 49/49 tests natifs et 11/11 rapides.
- Audit indépendant du parent complète ces vérifications.

## Limites
Ces tests sont logiciels et exploratoires, pas une validation d'une loi physique ou d'un régime. Essais sous Linux/Python 3.12 ; spawn forcé n'est pas Windows/macOS réel ; Numba/Plotly non présents, non testés. Les métadonnées déclaratives ne prouvent ni existence d'un capteur, ni précision temporelle en amont, ni causalité ; une grille régulière peut déjà être sous-échantillonnée. Les vingt-neuf champs sont des sorties hétérogènes, pas autant de preuves indépendantes. Aucun nouveau seuil, correction statistique, étalon ni pondération adopté. Campagnes et résultats de recherche restent à côté de l'outil.
