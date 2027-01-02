# Reproduction de S122

V3.6.1 `research/S120/A/TLog_V3_6_1_Universel_Candidate.py` reste figée (SHA-256 b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732). Utiliser les recettes propres aux quatre sous-campagnes, gardées séparément : A (C9), B (atlas Markov et batteries F3), C (inverse et poids), D (source indépendante). Le helper A est `research/S116/D/run.py`. Les données synthétiques jointes dans l'archive complète sont régénérables ; le dossier D contient seulement résultats dérivés, code et provenance, pas les trajectoires brutes ni les documents tiers. Rechercher la source D via DOI et téléchargement publié ; vérifier l'empreinte avant reproduction. Ne pas inventer les mesures absentes.

Rejeux exacts additionnels depuis le dossier des fichiers racine dans le ZIP :

```sh
python joint_direction.py joint_results_replay.json
cmp joint_results.json joint_results_replay.json
python cadence_alias.py cadence_results_replay.json
cmp cadence_results.json cadence_results_replay.json
```

Le contre-audit croisé est sous `review/` et documente les comparaisons faites avec les sources simulées et les seuls agrégats D. Les données des quatre volets sont générées/obtenues indépendamment : les nombres de contrôles ne représentent pas des personnes ni des réplications physiques. Les statuts négatifs, refus et inconnus sont conservés.
