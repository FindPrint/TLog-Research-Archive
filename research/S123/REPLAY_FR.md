# Reproduction S123

Version de l'instrument : `research/S120/A/TLog_V3_6_1_Universel_Candidate.py`, SHA-256 b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732 ; inchangée.

- A : banc exact et audit rationnel, protocole et recettes dans A/README_S123_A_FR.md.
- B : données simulées appariées et mesures F3 dans le ZIP imbriqué ; procédures dans B/README_S123_B_FR.md. Les diagnostics après lecture de la réserve sont distingués du protocole principal.
- C : nuages régénérables et couronnes de retour rationnelles, recettes dans C/README_S123_C_FR.md.
- D : récupérer le fichier source directement de la source documentée (SHA-256 dans source_audit.json), sans le redistribuer, utiliser D/README_S123_D_FR.md. Sept blocs refusés, aucune donnée clinique ou mesure brute tierce incluse.
- Inverse : exécuter `python inverse_frame.py inverse_results_replay.json`; comparer à inverse_results.json. Pour le contrat réel : `python check_core_inverse.py /chemin/TLog_V3_6_1_Universel_Candidate.py cli_replay2` puis `diff -qr cli cli_replay2`. La sortie doit être nouvelle. R0 est archivée dans la sauvegarde privée, défaut de graine documenté avant toute interprétation des scores ; R1 utilisé.
- Contre-audit croisé : voir review/README_FR.md ; les contrôles ne sont pas des observations indépendantes.
