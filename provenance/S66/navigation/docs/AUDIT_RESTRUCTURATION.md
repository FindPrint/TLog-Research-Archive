# Audit indépendant de la restructuration S45-PUBLIC

Date : 24 décembre 2026. Périmètre : dépôt historique public au commit `662cdcced6a635bccededb4d3aa6573d87df2c5d` et fichiers complémentaires préparés pour sa restructuration. Cet audit de préparation est distinct de l'évaluation scientifique du projet et n'est pas une revue par les pairs.

## Résultats vérifiés indépendamment

| Contrôle | Résultat |
|---|---|
| Six ZIP complémentaires | CRC intégral réussi; 3 977 membres originaux, chemins relatifs, uniques entre ZIP, sans remontée de répertoire |
| Identité des artefacts | 3 977/3 977 SHA-256 concordent avec les manifestes de l'archive cumulative S45 (métadonnées seulement pour l'archive privée). Chaque artefact supplémentaire a été relu depuis le futur contenu public |
| Nouveauté de publication | 0 des 3 977 empreintes ne figure parmi les 5 414 empreintes distinctes des fichiers et des manifestes des archives de la base publique (5 545 entrées ZIP). Ceci vérifie l'absence d'identité binaire avec le corpus de base, pas une nouveauté scientifique |
| Inspection de prudence | 3 939 fichiers textuels (y compris gzip décompressés) et 7 360 tableaux dans 38 fichiers NumPy ouverts sans pickle. Aucun motif testé d'adresse e-mail, identifiant explicite participant/patient/subject, jeton GitHub/AWS, clé privée n'a été trouvé. Les résultats ne prouvent pas l'absence de tout renseignement sensible; le contrôle ne couvre pas tous les contenus historiques |
| Navigation | 178 liens Markdown relatifs présents dans les nouveaux documents hors instantanés historiques, tous résolus dans l'union base + restructuration après décodage URL. Les URL externes et ancres internes ne font pas partie de ce contrôle |
| Registre de données | 22 lignes CSV = 22 objets JSON à l'identique; 8 sources avec URL et SHA-256 épinglés; `fetch_source.py --list` réussi; refus (statut 2) sans acceptation des conditions et avec destination située dans le dépôt. Aucun téléchargement de données humaines effectué lors de cet audit |
| Licence | MIT explicitement limitée aux seuls droits détenus sur le contenu original. Les données et composants tiers ne sont pas relicenciés; provenance/droits incertains explicitement qualifiés. Vérification documentaire, pas un avis juridique ni une certification de toutes les licences historiques |
| Citation | `CITATION.cff` analysé en YAML; version CFF 1.2.0, référence du dépôt et consigne de citer version/commit/campagne. Pas de DOI inventé. Pas de validation exhaustive de schéma CFF réalisée |

## Rejeu scientifique depuis les archives publiques

Sur une extraction indépendante des archives publiques, sans données privées, les scripts `S45/root/c4_exact.py` et `S45/relations/analytic_contract.py` ont recalculé leurs JSON de résultat exactement à l'octet près. Ils vérifient notamment le gain conditionnel d'un bit pour le témoin XOR, l'absence de gain des différences déterministes conditionnellement aux données complètes, et l'apparition d'une interaction statistique d'ordre trois avec contexte commun masqué (coefficient logit d'ordre trois −0,23293675685250684, pourtant nul lorsque le contexte est observé).

Le rejeu Blackbox `S45/blackbox/replay_saved_panels.py` a reconstruit les comparaisons des 192 panneaux conservés et son JSON à l'octet près : il teste les calculs de rang sur les caractéristiques retenues, pas une régénération complète des substituts des 192 panneaux.

## Limites, prudence et prochaine étape

Les tests d'intégrité, résultats exacts et garde-fous ci-dessus ne prouvent pas l'universalité de TLog. Les six ZIP ne représentent qu'une sélection synthétique documentée, et la consultation des originaux de recherche non synthétiques dépend des droits et de la disponibilité des dépositaires. Les campagnes historiques longues, les réplications complètes des données humaines et les autres bancs de S45 ne sont pas réexécutés par ce contrôle. Les scripts et théories existants restent séparés des nouvelles preuves et de l'outillage de reproduction. La sélection préserve les résultats négatifs comme les résultats positifs.

**Recommandation :** conserver un manifeste global des fichiers publiés, évaluer l'intégrité sur un clone propre, puis exécuter la CI et consigner séparément le niveau atteint : contrôles logiciels, rejeux archivés, recalcul scientifique limité, campagne complète ou non rejouée. Après restructuration, réexaminer les limites connues de C4 sans promouvoir un résultat descriptif ou local au rang d'une nouvelle classe physique.
