# S82 — Correction de publication R1

La branche R0 commit `4dadb85e81b4890c6b1cd28aa17b1b519209a4a9` a correctement échoué aux deux contrôles de préservation S68, GitHub Actions [run 52358548456](https://github.com/FindPrint/TLog-Research-Archive/actions/runs/52358548456). Message `Mapped tracked bytes changed: data/SOURCES.csv -> data/SOURCES.csv`. Le plan historique S66 maintient `data/SOURCES.csv` et `data/SOURCES.json` aux mêmes chemins et octets.

La correction restaure les deux fichiers exacts du parent S81 et publie la seule entrée Wellington comme `data/SOURCES_S82.csv` et `data/SOURCES_S82.json`. Les deux formats concordent. La version R0 de la branche reste dans Git et dans la sauvegarde privée antérieure. Les six archives scientifiques ne changent pas; ce correctif documentaire est distinct de la correction arithmétique post-HELD D-R1. Aucun test affaibli, aucun monolithe ni théorie modifié.
