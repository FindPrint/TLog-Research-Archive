# S83-D — Construction et validation technique du monolithe V3.3 candidate

**Conclusion : candidate autonome, vérifiée expérimentalement au niveau logiciel. Ni la qualification physique ni l'adoption scientifique ne sont revendiquées.** Les modules de décomposition et de calibration sont opt-in, leur validation scientifique est distincte, et le moteur historique fonctionne selon ses chemins d'origine. Les campagnes, fichiers théoriques candidats C1–C8 et résultats de recherche ne sont pas intégrés au Python opérationnel.

## 1. Identité et périmètre exacts

- Entrée originale V3.2.7 : SHA-256 c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7. Fichier inchangé.
- Sortie unique TLog_V3_3_0_Universel_Candidate.py : 22 299 lignes, 855 901 octets, SHA-256 **84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3**.
- Scellement canonique intégral : c2da648792747c63294e474bb65f72b0d5fd72518c1a12e52363998fb59bcaad. 24 sections vérifiées et inventaire exact des 29 champs vérifié. Les sorties --theory et --theory-original sont identiques aux octets de V3.2.7. L'archive historique n'est pas embarquée.
- Audit AST des fonctions : **328/331 anciennes fonctions top-level inchangées** (calculs natifs, F3, estimateurs, voies historiques, tests historiques). Les trois fonctions modifiées sont exclusivement main (aide), v25_manifest (identité et provenance) et v30_capabilities (inventaire). Les trois classes top-level historiques aussi sont inchangées ; la revue indépendante compte 331/334 définitions conservées. Les 28 nouvelles fonctions sont des fonctions explicites, pas des wrappers de remplacement des anciennes.
- 23 instructions d'enregistrement dispersées (tables initiales et mutations) remplacées par **une seule table statique des routes et une seule table statique des autotests**, en section 23. Tous les anciens noms, entrées, aliases et tests sont préservés (12 routes anciennes et 11 suites complémentaires anciennes). Deux routes et deux suites de tests nouvelles.
- Le fichier contient des points d'entrée directs et des blocs cohérents nommés. Pas de chargement d'un ancien fichier, pas de chaîne de monkeypatch, pas de placeholder, pas de dépendance aux fragments de construction. Les fragments section21.pyfrag, section22.pyfrag et build_candidate.py présents dans le ZIP sont des preuves de construction et ne sont jamais chargés par le monolithe.
- Dépendances **NumPy et SciPy** comme dans V3.2.7, Python 3.10+ annoncé. Tests effectifs Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Linux x86-64. La portabilité sur Windows/macOS et processeurs différents reste à confirmer ; le test local ne constitue pas une certification multi-architecture.

## 2. Section 21 — Décomposition contrôlée

detrend_series et detrend_request préservent la série brute décodée float64, un hash de la représentation reçue, la tendance et son ancre numérique, le résidu, le support d'ajustement exact et des états par slot. Les valeurs manquantes ne sont pas supprimées. Des zéros réels, des valeurs manquantes et des refus sont distingués.

- Trois méthodes : affine rétrospective, affine causale par fenêtre antérieure, affine causale de préfixe antérieur. Les bornes d'ajustement causales s'arrêtent à l'indice exclusif du point courant. Une lacune ou un changement d'axe impose une rupture de support, jamais une reconstruction silencieuse. La tendance à grande translation est calculée dans des différences ancrées et mises à l'échelle.
- L'axe, l'ordre, les unités et le contrat de cadence/gap sont explicites ; les horodatages numériques exacts peuvent être fournis en chaîne décimale pour conserver un grand offset. L'axe time exige une cadence déclarée et la provenance de l'horloge.
- La recomposition en coordonnées ancrées est auditée à l'arrondi près, pas forcée à l'identité du float64 absolu. Une série constante reste transformable en tendance constante et résidu zéro, sans créer de faux estimateur disponible. Une variation non résolue est refusée.
- Batterie optionnelle : uniquement une tranche contiguë commune de slots collectivement disponibles, appliquée à chacune des trois séries avec les mêmes paramètres de backend. Les 29 champs restent individuels et qualifiés ; la même tranche d'entrée n'implique pas des supports internes égaux, une taille effective ni une dimension physique. Si plusieurs tranches sont disponibles, aucune n'est choisie ou concaténée en douce. Une représentation peut rester intégralement non estimable.
- Nulls fournis explicitement : même politique de transformation et contrôle de masque, aucun générateur de nuls ni p-valeur automatique. La transformation des résidus change l'énergie/covariance ; une hypothèse nulle doit subir la même opération et des contrôles indépendants. Un ajustement rétrospectif peut faire disparaître une vraie rampe et dépend de la suffixe ; après une réelle marche, le résidu causal peut revenir à zéro lorsque la tendance s'adapte. Le brut, les paramètres et les résidus sont conservés précisément pour ne pas conclure abusivement.

## 3. Section 22 — Calibration conditionnelle, distincte du detrending

calibrate_scalar_flow n'utilise ni la projection de la section précédente, ni un TLog dérivé, ni une géométrie calculée à partir du couplage pour fabriquer les étalons. Elle exige un couplage brut positif, un rapport de longueurs physiques déclaré, une interaction et une provenance de mesures et de dimensions externes, ainsi que TRAIN/HOLDOUT en groupes déclarés indépendants avec identifiants distincts.

Le modèle intégré est celui de du/dln(b)=c(dc−D)u−a*u², ajusté numériquement dans des bornes explicitement fournies (sans présupposer 4). Il requiert au moins trois niveaux D connus, au moins deux groupes par niveau ; vérifie rang/conditionnement normalisés et bornes actives ; utilise la première mesure u0 comme ancre, sans modèle d'erreur sur cette ancre. Le HOLDOUT ne réajuste ni c, dc, a, ni les bornes ni les critères. Les groupes de test sont scorés en log-couplage et en inversion de dimension ; les seuils et la couverture attendus sont déclarés en amont par l'utilisateur. L'inversion cible n'est disponible que si le HOLDOUT satisfait les seuils et si l'acquisition/estimation reste dans le support TRAIN et hors frontières. Une absence d'intervalle d'incertitude calibré est explicitement signalée.

Les valeurs D_declared, D_dyn, d_geometry, dc_fit restent séparées, les deux mesures n'étant pas moyennées. La géométrie du groupe cible est une déclaration externe séparée, elle n'entre jamais dans le calcul inverse. Les identités textuelles ou géométriques des sources peuvent être déclaratives, pas preuves d'indépendance : même nom de source est signalé. Ce calibrateur peut fonctionner sur un témoin de loi scalaire connue mais ne détecte pas automatiquement un couplage caché, une interaction multiple, une correction supérieure ou un changement de support physique. La précision sur un HOLDOUT déclaré n'est pas une garantie de loi universelle. Les expressions T_log=(d−4)ln(n) et le chemin scientifique historique ne sont pas modifiés et aucun enchaînement automatique ne relie les deux nouvelles routes.

## 4. Vérifications effectuées

| Contrôle | Résultat |
|---|---:|
| Contrôle --verify, théorie, registre et sceaux | 24/24 sections + intégrité complète |
| Tests natifs complets | 49/49 |
| Tests rapides natifs | 24/24 |
| Tests F3 | 9/9 |
| Extensions historiques préservées | 89/89 (11 suites) |
| Nouvelles extensions : décomposition/calibration | 24/24 (14/10) |
| Tests déclarés couvrant le monolithe | **195/195** |
| Ancien banc CLI S81 reproduit tel quel | **27/27** |
| Nouveaux contrôles de contrat et parité autonomes | **69/69** |
| Revue indépendante de la candidate finale (archive V distincte) | **128/128** |

Les nombres portent sur des contrôles logiciels qui se recouvrent potentiellement ; ils ne sont pas des groupes expérimentaux additionnels. Les sorties de --selftest-all restent strictement JSON sur stdout, journaux stderr. Les 69 contrôles autonomes couvrent les deux modes causaux sous préfixes et suffixes invalides, lacunes, doublons, unités, grands offsets, vrais changements de niveau, batterie sur support commun, refus de constantes, même politique de transformation des nuls, parité native/F3, calibration vérifiée contre solve_ivp sur témoin numérique indépendant, absence de réajustement HOLDOUT, insuffisance d'étalons, support d'inversion, CLI JSON/CSV et erreurs, sécurité des chemins, sorties strictes, théorie et routes F1/F2 identiques hors metadata, import silencieux.

Les nouvelles sorties CLI refusent une destination existante (même sans alias) afin d'éviter un écrasement silencieux ; écriture de sortie via fichier temporaire puis lien physique exclusif, échec sûr si indisponible. Les anciennes routes gardent leur comportement et leurs gardes. Les erreurs de JSON non standard, double clé ou sous/surdépassement d'une valeur non nulle sont refusées. Ce contrôle est une sécurité de chemin et de support, pas une garantie contre des modifications concurrentes malveillantes de répertoire ni une validation de précision instrumentale.

## 5. Rejeu et guides

GUIDE_V3_3_FR.md (détaillé) et GUIDE_V3_3_EN.md (anglais) présentent les routes, exemples utilisables, l'architecture et les limites scientifiques. Les deux JSON example_detrend.json et example_flow_calibration.json sont des fixtures logicielles simulées, pas des résultats de recherche.

Pour reproduire la construction, conserver l'organisation suivante (depuis un dossier de travail distinct) :
- shared/TLog_V3_2_7_Universel_Candidate.py, obtenu depuis la Release S81 et vérifié par le SHA ci-dessus ;
- D/ : fichiers de cette archive ; le Python final dédié est livré séparément.

Dans D/ :

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    sha256sum -c MANIFEST.sha256
    python build_candidate.py
    sha256sum TLog_V3_3_0_Universel_Candidate.py
    python TLog_V3_3_0_Universel_Candidate.py --verify
    python TLog_V3_3_0_Universel_Candidate.py --selftest-all
    python probe_S81_unchanged.py TLog_V3_3_0_Universel_Candidate.py
    python test_v33_contracts.py
    python TLog_V3_3_0_Universel_Candidate.py --detrend --input example_detrend.json
    python TLog_V3_3_0_Universel_Candidate.py --calibrate-flow --input example_flow_calibration.json

Les temps d'exécution et les diagnostics runtime peuvent varier. Les sorties historiques sont archivées séparément dans l'archive technique ; les résultats attendus sont les contrôles logiciels, pas l'identité de leurs durées. Ne pas écraser les archives originales avec des fichiers produits par le rejeu.

## 6. Décision

La candidate V3.3 apporte une interface de mesure plus cohérente et deux fonctions conditionnelles explicitement qualifiées. Elle ne doit pas être présentée comme un changement de théorie ou une adoption de calibration physique automatique. Les résultats négatifs des campagnes restent indispensables pour décider, par domaine et sur des données indépendantes, de l'utilité et des limites de ces deux voies.
