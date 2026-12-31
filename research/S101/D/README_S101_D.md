# S101-D — Audit métrologique des variations et réparation C4 indépendante

V3.4.2 gelée : SHA-256 `950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06`. Candidate dérivée V3.4.3-candidate-s101-c4 : 24 235 lignes, 968 998 octets, SHA-256 `569e51d33e28fc16a5fd1c01fe1a895af774a276dd42ec894aa7952ddb3e9e1b`.

## Constat et limites

Pour des valeurs alternées `1` / `nextafter(1,2)` sur 96 slots temporels, la portée binaire64 égale 2,220446049250313e−16. La batterie H8 refuse les 29 champs (`REFUSED_PREFLIGHT`, `unresolved_resolution`), mais l'option de proxy C4 dans `_h8_direct()` normalise tout de même cette variation et donne autocorrélation −1. Même problème avec une résolution instrumentale déclarée 1e−8 et un écart 1e−10. Le proxy est donc incohérent avec la qualification du flux. Il ne prouve pas un ralentissement ou une transition. Cette incohérence est indépendante de la défaillance StandardScaler de S100-C, qui se trouve à l'extérieur du monolithe, dans la campagne et son modèle de prédiction.

La correction minimale réemploie `v25_resolution_contract(values, cfg["resolution"])` avant `_zscore`. C4 s'abstient quand l'étendue est constante, numériquement indéterminée ou non résolue. C1 conserve l'étendue numérique finie et son statut « not a bound proof ». Les mesures C1/C4 externes déclarées, les estimands, les 29 valeurs, les modèles nuls et la référence 4 restent identiques. Le cas d'une autocorrélation effectivement calculée à zéro sur un flux résolu est distinct de la constante. Aucun nouveau moteur ni route, aucune moyenne d'ancres, aucune promesse de diagnostic physique. Le détail d'utilisation se trouve dans `GUIDE_C4_FR.md`.

L'audit AST compare les 390 définitions de niveau module : 387 exactement inchangées, zéro ajout/suppression, trois modifications (`_h8_direct`, ses contrôles `h8_selftest`, et métadonnées `v25_manifest`). 22/25 sections source sont inchangées à l'octet près; seules la version, la section H8 et la provenance manifeste diffèrent. Le calcul des profils signés, les deux textes théoriques, l'analyse de l'échelle, le registre et la batterie restent inchangés. `--verify` vérifie tous les sceaux et les références originales. Le nouveau fichier est autonome, les campagnes externes restent séparées.

## Dérivés et pistes futures

`QUALIFICATION_DERIVES_FR.md` distingue les valeurs zéro, la résolution des différences et de leurs extrémités, la dispersion de TRAIN insuffisante et le support d'évaluation; aucun changement automatique de la standardisation d'un modèle. Elle consigne un autre témoin distinct sur la loupe historique (`historical_loupe_witness.py`, `HISTORICAL_LOUPE.json`) : l'amplitude z peut être grande pour des nuls quasi constants, même si le rang reste grossier; ce témoin direct ne démontre pas que des nuls générés en CLI donnent toujours ce cas. Cette voie mérite une campagne dédiée ultérieure. Le module E (intervalles d'échelle pour comparaison POWER/MARGINAL) demeure extérieur : le contrat H8 actuel n'accepte pas ces intervalles et le cas physique historique est ambigu. Ne pas intégrer deux hypothèses à un correctif logiciel déjà qualifié.

## Reproduction

Le présent volet ne contient pas les deux versions historiques ni une seconde copie du candidat; récupérer les monolithes gelés par leurs releases du dépôt public et confirmer leur SHA. Pour les scripts à arguments explicites, exécuter depuis la présente archive :

```sh
python build_candidate.py --parent /chemin/V342.py --out TLog_V3_4_3_Universel_Candidate.py
python audit_ast.py --parent /chemin/V342.py --candidate TLog_V3_4_3_Universel_Candidate.py
python test_c4_proxy.py --parent /chemin/V342.py --candidate TLog_V3_4_3_Universel_Candidate.py --out REGRESSION_NOUVELLE.json
python historical_loupe_witness.py /chemin/V342.py --out HISTORICAL_LOUPE_REPLAY.json
python TLog_V3_4_3_Universel_Candidate.py --verify
python TLog_V3_4_3_Universel_Candidate.py --selftest-unified
```

Versions V3.4.0/3.4.1/3.4.2 et leurs empreintes figurent dans l'archive publique. Les rejeux historiques S94/S95 sont adaptés uniquement aux chemins relatifs, au nom et à la chaîne de version; aucun seuil ou assertion numérique retouchés. Le premier rejeu utilisant le suffixe interne `_S101.py` rendait l'aide argparse d'une route plus longue (une ligne de retour supplémentaire), bien que les options soient identiques. Les deux échecs initiaux sont préservés avec le texte d'aide. Le nom public canonique résout cette première différence. Une seconde différence de retour à la ligne dans l’aide Blackbox vient de la chaîne de version plus longue : elle aussi est conservée avec son diff. Le troisième rejeu fixe `COLUMNS=300` pour les deux versions, conserve toutes les assertions et normalise seulement les chaînes de version et noms de fichier comme les scripts d’origine. Aucun changement de la candidate entre ces essais.

Les chemins de travail locaux présents dans les journaux d'erreur ont été remplacés par `REPLAY_ROOT/` dans l'archive publique, sans changement des messages, options ou assertions. Les journaux originaux sont conservés hors de cette archive. Les résultats numériques JSON ne sont pas redressés.

## Vérifications du correctif ciblé

- `--verify` : sceau source et 25/25 sections, registre et théorie conformes.
- `--selftest-unified` : 228/228 (24 rapides natifs, 9 F3, 195 extensions, dont H8 10/10).
- `--selftest-all` : 277/277, dont 49 natifs complets. Aucune validation physique par ces tests.
- `test_c4_proxy.py` : 214/214 assertions externes, double rejeu JSON identique à l'octet près (`18883e4a5cd6f8b6c68cd113cdb0b88556b4fcd610b917de949ad9ad91c0801c`); oracle de corrélation à partir de rationnels exacts, deux moteurs, variance constante, résolution et zéro, CLI et contrats conjoints, parité des champs et profils.
- Audit indépendant de la racine S101 : 268 assertions supplémentaires (échelles de valeurs 1e−50, 1, 1e50, moteurs natif/F3, invariance au suffixe et cutoff). Livré séparément du présent ZIP, avec son propre code et ses résultats.

Pour les suites historiques, placer ce dossier dans l'arborescence `s101/D/`, le candidat canonique dans `s101/D/`, et les versions V3.4.0/V3.4.1 téléchargées et vérifiées dans `s95/` aux noms originaux. Lancer les deux scripts sous `COLUMNS=300 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`, depuis une copie de travail. Le contrôle S94 contient les anciens exemples JSON, tous synthétiques.
- Rejeu S94 : 1 581/1 581 assertions historiques réussies avec largeur fixée; S95 : 418/418 assertions réussies avec largeur fixée, y compris les comparaisons CLI des 27 routes, les profils H8 et les textes théoriques. Les deux échecs précédents de rendu d'aide sont conservés, pas transformés en succès historique.
