# Utilisation de TLog V3.1.0 candidate métrologique
**Un seul script autonome lisible.** SHA-256 : d147db35c3ae44609d1c4682f2b4e6dade9c9ac4eb30ce4386dd6f1b9473369f. Parent V3.0.1 : b7b772cbad8f68dec6f6cea23a675117759b92fedacded211bfd1636ae209e2c. Le parent reste disponible, sans modifier ses octets.

Prérequis : Python compatible (validation Python 3.12), NumPy/SciPy. Les extensions historiques optionnelles peuvent demander des dépendances supplémentaires. Aucun ZIP, fichier de résultats ou téléchargement externe n'est nécessaire au moteur natif. Les textes théoriques, quatre classes et 29 champs restent dans le fichier ; la recherche S51 est à côté.

```bash
python TLog_V3_1_0_Universel_Candidate.py --verify
python TLog_V3_1_0_Universel_Candidate.py --selftest-all
python TLog_V3_1_0_Universel_Candidate.py --help-all
python TLog_V3_1_0_Universel_Candidate.py --mode voie1 --input serie.csv --column signal --csv-header yes --output resultats.json --support-output support.json
```

Le nouveau contrat apparaît dans `fields.InformationD1.known_support` de support.json : m, tau, nombre de vecteurs, huit échelles, nombres de cellules, entropies en nats, nombre d'échelles retenues et égalité exacte des entropies si les gardes sont satisfaites. `GRID_ENTROPY_CONSTANT_NOT_PHYSICAL_ZERO` signifie pente mathématique zéro sur la grille retenue, pas dimension physique nulle et pas régime de saturation. `GRID_ENTROPY_VARIATION_PRESENT_NOT_PHYSICAL_VALIDATION` signifie variation observée, pas mesure physique certifiée. `NON_ESTIMABLE_SUPPORT` conserve le fait qu'une pente n'est pas qualifiable à ce support.

La valeur brute historique InformationD1, le statut historique, les ancres, F1/F2/F3 et les verdicts restent numériquement inchangés. Ne pas standardiser une pente brute d'arrondi d'une grille plate comme signal physique. D1 F3 utilise une autre définition, non visée par cette extension. Les champs de support ne fournissent pas une taille effective indépendante ou un intervalle physique de confiance.

Le candidat a 101/101 tests logiciels intégrés (49+26+9+6+5+6), indépendamment d'une validation physique. Les recherches négatives S51 ne permettent pas de modifier T_log, le seuil 4, la composition de C4 ou les seuils opérationnels. Les résultats de recherche et modèles entraînés sont archivés séparément. Cet outil exploratoire n'est pas un dispositif de diagnostic ni une preuve de causalité.
