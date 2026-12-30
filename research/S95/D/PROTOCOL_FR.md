# S95-D — contrat logiciel H8 multiflux, version candidate

## Objectif et périmètre

L'intégration candidate est uniquement logicielle. Le parent V3.4.1 (SHA-256 `38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2`) demeure intact. Ne pas changer les estimateurs, les classes historiques, le corpus théorique, les valeurs de référence ni les résultats des expériences antérieures. Ne pas introduire un moteur parallèle ou une moyenne d'ancres.

Le prototype externe S92-E avait démontré la faisabilité de l'orchestration H8 + S57, y compris l'alignement conjoint de rôles déclarés. S95-D reprend cette idée dans l'entrée statique `--h8`/`--analyze`, avec un sous-ensemble volontairement strict : mêmes coordonnées exactes et préfixe intégral numérique. Les acquisitions hétérogènes et données manquantes restent analysables par les anciennes routes séparées, mais ne sont pas déclarées comme un support conjoint parfait. Une disponibilité par slot exclusive est explicitement déclarée, jamais certifiée par le logiciel.

## Critères de vérification technique

1. Source déterministe, fichier autonome, SHA du parent intact, 25 sections, deux textes et registre identiques ; aucune suppression des définitions historiques ou routes existantes.
2. Quatre catégories de rôle, 29 champs complets par rôle et fenêtre lorsque le contrat est adéquat ; toutes les fenêtres à fin commune et longueurs croissantes ; conservation des coordonnées exactes et statuts.
3. Préfixe strict, pas de fuite numérique : suffixes de types et longueurs asymétriques non utilisés, valeur déclarée tardive non décodée, refus des coordonnées dupliquées, des trous, des discordances d'unité, de groupe ou de provenance, des rôles ambigus et des budgets excessifs.
4. Réutiliser exactement les résultats H8 du parent pour chaque rôle, sauf version et correction Holm conjointe explicitement ajoutée au schéma multiflux ; ajuster sur tous les tests marginaux numériques déclarés, refus inclus. Ne pas attribuer à ces p-valeurs un nul inter-flux, une causalité ou une calibration physique.
5. Profils signés d'un même champ entre tailles de fenêtre, dans chaque rôle ; vecteurs de signes non agrégés, paires de rôles orientées et orientations inter-champs explicitement déclarées. Les modifications de support interne ne sont pas certifiées comme un estimand invariant. Ne pas convertir les catégories en amplitudes ou les sorties non estimables en zéros.
6. Avertissements de copie exacte/affine sur tous les couples de rôles, distincts d'une preuve d'indépendance ou de fuite. Pas de diagnostic d'une relation physique.
7. CLI strict JSON, refus d'écrasement, test du fichier unique isolé, rejeu de la fixture, comparaison aux anciennes routes et vérification intégrée complète.

Les données des tests sont exclusivement synthétiques, sans étiquette médicale, sans domaine cible, et ne sont pas utilisées pour une calibration de la théorie. Ces critères vérifient la correction de l'interface et de la composition des fonctions existantes, non une performance scientifique. Les tests de S95-A/B/C sont séparés ; aucun résultat de ces campagnes n'est incorporé au monolithe.
