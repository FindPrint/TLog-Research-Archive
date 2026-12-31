# TLog V2.5.2 – séparation logique du monolithe universel
Auteur du cadre théorique : TagPrint / Zackary Drasse-Ménard. Révision logicielle expérimentale, **sans adoption scientifique ni modification de la théorie**.

## Distribution
Le fichier `TLog_V2_5_2_Pipeline_Universel.py` reste seul nécessaire (sources Python lisibles, sans archive de code ou données intégrées). Le dossier courant ne fait pas partie des dépendances d'exécution : il rassemble uniquement le constructeur de version et les preuves de vérification. Les campagnes scientifiques restent dans la distribution de recherche séparée.

Parent S24 : SHA-256 `2c90a1dd7be8d512ac50cc76a1c12fa9f751242786aa338cea568515965f430a`. Candidat exact S25 architecture : SHA-256 `65d601e7c8f6c4e4eb9bb9cfc47dea0402538b57078fe4cba2764f01c46e2dc7`. Deux textes théoriques exacts S24, 18 050 et 19 862 octets, respectivement a9cf6880… et faab2271…. L'ancienne empreinte documentaire externe non authentifiée reste une référence historique, pas une nouvelle preuve.

## Huit sections, dans leur ordre de lecture
1. Théorie et contrats (textes, conventions, dépendances, constantes).
2. Numérique et prétraitement (continuité, résolution, transformations).
3. Registre des estimateurs (29 champs, quatre classes, ancres).
4. Nuls, incertitude, porte C4 (bootstrap, IAAFT, stress).
5. Triangulation et voies (Voie 1, Voie 2, nuage).
6. Axes multi-flux (scans, seuils, contrôles, parallélisme).
7. Extensions et compatibilité (discret, ablations, qualification, branche historique).
8. Tests logiciels et interface (commandes, docteur, vérification).
Chaque section possède une empreinte SHA-256 vérifiée sur ses octets exacts. Le manifeste externe est la référence lors d'un contrôle de distribution : les empreintes embarquées ne constituent pas une signature cryptographique d'auteur. Un commentaire modifié dans la section 02 provoque effectivement un code retour 1.

## Compatibilité historique
La branche v6.2 n'est plus un deuxième chargement du même fichier. Une fabrique lexicale statique initialise les imports et définitions historiques une fois à la demande, derrière une vue de 322 cellules Python. Les références mutables historiques restent partagées dans cette instance ; les quatre déclarations `global` sont transposées en `nonlocal`, et sept consultations de `globals()` sont redirigées vers l'espace historique. Deux temporaires de compréhension `n`, `m` apparaissent dans la table de symboles de Python 3.12 mais ne sont pas des exports : ils sont explicitement exclus par le constructeur. Le noyau conserve ses propres constantes et ses versions.

Deux fonctions de pont au niveau module rendent les processus Monte Carlo sérialisables par multiprocessing. Elles initialisent de manière paresseuse la même branche lorsqu'un worker spawn démarre un nouveau processus ; aucun rappel du chargeur de source, aucun code compressé, `exec`, `eval` ou `compile` dans le fichier utilisateur. L'unique `__import__("numpy")` hérité effectue un import ordinaire d'une dépendance nommée ; ce n'est pas un rechargement dynamique de code.

L'objet de compatibilité `v25_pipeline_module()` fournit un accès aux attributs historiques et leur écriture, mais ce n'est plus un ModuleType enregistré sous un alias de chargement. Les clients utilisant un import du précédent alias interne ou une introspection spécifique au module Python ne bénéficient pas automatiquement de cette interface interne. Les commandes CLI publiques et l'accès programmatique aux fonctions sont conservés.

## Contrôles exécutés
- Empreintes des huit sections et deux textes ; mutation isolée détectée ; pas de définition publique tardive dupliquée dans les portées auditées ; corps AST natifs conservés, seuls manifeste et chargeur de compatibilité adaptés.
- Point d’entrée final `--selftest-all` : code retour 0, 49/49 natifs et 11/11 rapides, dont tests walk-forward hérités.
- Parité S8, S10, S11 : 3/3 sorties CLI exactement identiques à l'octet près.
- Test de parallélisme historique non dégénéré : 24/24 itérations réussies pour chaque mode, référence S24 séquentielle, candidat séquentiel, deux vrais processus fork et deux vrais processus spawn (ce dernier forcé sous Linux). Sorties scientifiques identiques, score maximal 0,5330620878577449, seuil 50,769230769230774 %. Exclus uniquement des empreintes : le budget de workers, chunksize, nombre de workers et éventuelles durées, qui décrivent l'exécution et non le calcul scientifique.
- Avant activation historique : aucun import pandas/matplotlib/seaborn/numba. Vérification de l'identité de l'espace mis en cache, écriture de TARGET_MODE visible depuis la normalisation historique, et isolation des numéros de version. Walk-forward horizons 1 et 3 identiques.
- Le premier petit banc parallèle à contrôle [0,1] a validé le transport mais produisait un score dégénéré nul ; conservé comme preuve exploratoire du test logiciel uniquement. Il est remplacé par le banc sur l'unité de contrôle historique [0,100] dont le score est non nul, préservé dans `legacy_parallel.json`.
- CLI réelle v6.2 mode fast, fixture historique 128 observations, `--max-workers 2`, code retour 0. Le master scientifique correspond à S24 workers=1 hors 17 feuilles strictement documentaires (chemin CSV, budget de processus et mémoire, chunksize et nombre de workers). 18 fichiers CSV/JSON auxiliaires identiques à l’octet près. Le mode fast a 12 itérations, donc ce chemin n’active pas le pool ; le banc séparé 24 itérations ci-dessus démontre les deux processus réellement utilisés. Pas de validation des modes full/robust.
- Ces tests attestent la compatibilité sur les fixtures et interfaces couvertes, pas une preuve de généralisation physique, une validation de toutes les configurations historiques, un gain de performance ni un changement de seuil.

## Limites
Python 3.12/Linux. Spawn forcé démontre le transport entre processus sur cet environnement, pas un test natif Windows ou macOS. Numba/Plotly non installés : chemins dépendants de ces paquets non certifiés. Le chemin fork hérité comporte l'avertissement de Python relatif à un processus multithreadé : constat conservé, aucun blocage observé dans cette fixture. La préservation lexicale n'isole pas les effets de bord des bibliothèques globales (configuration matplotlib, variables d'environnement) lorsque cette branche est réellement activée, comme dans le code original. Aucune nouvelle prétention scientifique.

## Reproductibilité
Depuis la racine du dossier de recherche S24 et S25, exécuter :
```sh
python S25/architecture/build_v252.py
cd S25/architecture
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python TLog_V2_5_2_Pipeline_Universel.py --verify
python TLog_V2_5_2_Pipeline_Universel.py --selftest-all --output selftest_all.json
python audit_structure.py
python audit_legacy_parallel.py
python TLog_V2_5_2_Pipeline_Universel.py --s8-discrete --test --output s8.json
python TLog_V2_5_2_Pipeline_Universel.py --s10-ablation ../../S23/outil/fixtures/flux.csv ../../S23/outil/fixtures/flux_held.csv --output s10.json
python TLog_V2_5_2_Pipeline_Universel.py --s11-guard --test --output s11.json
```
Le constructeur reproduit le fichier à partir de la source S24 gelée (Python 3.12 pour le contrôle symtable). L'exécution de l'outil livré est indépendante du constructeur et de la recherche.
