# Reproduction locale S91-C
- Python 3, NumPy et scikit-learn (voir `ENVIRONMENT.txt`).
- Télécharger les deux ZIP sources selon SOURCE.md, conserver les noms `wind_source.zip`, `chamber_source.zip`, et leurs SHA-256. Installer le monolithe exact au chemin relatif `../../s90/E/TLog_V3_3_2_Universel_Candidate.py` par rapport à ce dossier. Ne pas le modifier.
- Le gel préheld historique, conservé dans la sauvegarde privée, contient les scripts et fits. Si on ne possède pas ce jalon privé, on peut reconstruire un nouveau gel local en exécutant :

```bash
python run.py freeze
python field_latency.py freeze
python -c 'import run; run.archive("S91_C_PREHELD.zip",["run.py","PROTOCOL.md","SOURCE.md","analyze.py","audit.py","convert_local.py","field_latency.py","fit_aggregate.json.gz","field_latency_fit_aggregate.json","dev_aggregate.json"])'
python run.py held
python run.py replay
python analyze.py
python field_latency.py held
python audit.py >audit_public.json
python report.py
```

Une reconstruction de gel sur une autre machine peut présenter des écarts d'arrondi, ce qui ne démontre pas une identité SHA globale. Ne jamais remplacer le gel historique par une reconstruction. Les fichiers `*_LOCAL` contiennent des profils et résultats par événement et ne doivent pas être transférés. `convert_local.py` exporte en CSV les fenêtres binned localement seulement; il ne crée pas les données originales. Les ZIP d’origine sont les sources officielles et ne sont pas inclus dans l'archive publique/privée du projet.
