# S70-V — Audit indépendant du registre, des résultats et des transports

## Périmètre
Source gelée V3.2.5 SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Registre 29 champs, 7/5/6/11 ; catégorie et valeurs numériques, 19 familles proposées de grandeur typée, classes de la théorie distinctes des états physiques. Le rapport REGISTRY_FR et le JSON exhaustif donnent les méthodes et supports natifs/F3, les dépendances et les règles d'interprétation. Aucun seuil, code opérationnel ni résultat de réserve modifié par l'audit.

## Résultats indépendamment recalculés
| Banque | Audit des vérités et décisions | Interprétation |
|---|---|---|
| A | 84 groupes, tangente scalaire indépendante (erreur 2,11e−14), 168 alias de lift ; 808 cellules de score, 8 portes | 2/8 positives : gain expansion sur carte standard vs simple, sur 47 groupes. Pas de C4 spécifique ni confinement, pas de prédiction purement prospective (FTLE inclut préfixe). |
| B | 248 groupes, 629 cellules, 757 relations, 3 portes | 0/3 ; 95/99 pseudo groupes égaux/meilleurs que S4 ; agrégation standardisée et non moyenne de dimensions. Résidus FIT non entièrement emboîtés, pas fuite HELD démontrée. |
| C | 319 groupes, 957 PLV reconstitués, 3 828 batteries, 1 143 MSE, 216 orientations, 864 lignes de chaîne (576 préfixes distincts) et 45 interactions | Critères primaires échouent ; 1/40 IND mais borne Wilson .1288 > .10. Interaction contre effets principaux seuls, non preuve irréductible d'ordre supérieur; aucune causalité. |
| D | 96 groupes, 418 cellules, 2 304 objets incl. D80=N80, 4 portes | 0/4 ; gain complémentaire sous seuil. Origine temporelle et fenêtre confondues en comparaison disjointe; phases décimées pas égales en compte à pleine acquisition. |
| E | 96 groupes, sigma oracle erreur 5,33e−15, 1 344 batteries, 816 cellules, 12 portes, 10 976 orientations, 56 448 valeurs de factorisation | 0/12 ; HELD amplification toute positive, impossible d'évaluer spécificité/ROC. Réserves distinctes et constatation rétrospective. |

Toutes les valeurs de gain/IC/p ajusté des portes annoncées ont été reproduites directement depuis prédictions archivées ; ce contrôle ne réentraine pas l'ensemble des modèles. Les oracles et cohérences algébriques sont vérifiés sur les données brutes (rapports par banque). Aucun modèle sérialisé n'a été exécuté. Rejeu empirique indépendant du premier groupe HELD fixé dans chaque banque : A4, B14, C12, D3 et E14 batteries (47 au total) identiques objet pour objet, trajectoires et labels identiques. Le premier groupe C a en outre été écrit séparément, SHA-256 ccdff5070628a1670b3cc881613cc30b9343723ddf1a954b7c8b23f6342238c3 identique.

## Limites communes
Une famille instrumentale « typed » utilisée en ablation peut regrouper des quantités distinctes dès lors qu'aucune moyenne de d n'est prétendue. Les ancrages de classe sont différents de vérités du régime. La redondance algébrique Hurst/DFA et spectre nécessite séparation des sources. Un chemin d'ajout ou une prédiction relationnelle ne démontre pas une interaction physique, une médiation ou une causalité. Les bancs synthétiques n'établissent pas de généralisation hors systèmes testés. Le résultat positif A n'isole pas T_log comme cause du gain. Toutes les sources sont synthétiques et aucune donnée humaine individuelle n'est contenue dans les archives auditées.

## Reproductibilité
`python registry_audit.py <source>`, `python A/audit.py <bank>` et les variantes B/C/D/E reproduisent les contrôles de données et portes. `replay_small.py` reproduit 5 petits groupes avec les scripts gelés et vérifie l'intégralité des objets. `archives.py` vérifie les archives finales (SHA/CRC/manifestes et unions des volumes lorsque pertinentes). ARCHIVES.json contient les empreintes et les comptes observés. Les contrôles de freeze des banques sont séparés des empreintes de transport. Les preuves de méthode restent distinctes des preuves scientifiques.
