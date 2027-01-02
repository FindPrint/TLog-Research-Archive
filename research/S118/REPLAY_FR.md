# Reproduire S118
Le ZIP public contient les résultats, scripts et jeux **synthétiques** de travail; aucune lecture numérique des valeurs CWRU n'a été utilisée. Les fichiers de Simulation-tlog ne sont pas recopiés. Les quatre rapports donnent les commandes propres à chaque expérience.

## Monolithe gelé
Télécharger [V3.6.0 candidate](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s117-multilevel-inverse-evidence/TLog_V3_6_0_Universel_Candidate.py). Vérifier SHA-256 `4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a`. Fournir le chemin aux scripts qui prennent --core ou TLOG_V360. S118-B conserve les traces de R1 et donne un pin R2 séparé, les mesures sont identiques. 
L'environnement est Python avec NumPy, SciPy et scikit-learn ; suivre les dépendances et graines gelées dans chaque protocole. Exactitude des fichiers annoncée pour l'environnement de calcul, pas pour toute architecture matérielle.

## Vérifier l'archive
Vérifier le SHA-256 du ZIP depuis ASSETS.md, puis le manifeste interne SHA256SUMS.txt après extraction. Ne pas écraser un répertoire existant. Certains gros fichiers nécessaires au rejeu ne sont présents que dans le ZIP public, pas dans l'arbre Git.

## Audit historique et audit indépendant
Récupérer [l'archive historique épinglée](https://codeload.github.com/FindPrint/Simulation-tlog/zip/c9ff4a3e1099bb64e37279bf0028096688030f7b). Construire une arborescence locale dédiée, sans exécuter les anciens notebooks :

```text
rejeu/
  simulation_audit/repo.zip
  s118/
    root/   # fichiers de coordination et script independent_review.py
    A/      # fichiers A
    B/
      public/   # scripts, rapports, agrégats B
      private/  # copie LOCALE des entrées B/replay_inputs (simulées)
    C/public/  # fichiers C
    D/
      public/   # scripts, rapport et résultat D
      private/  # copie LOCALE des entrées D/replay_inputs (simulées)
```

Le nom "private" reflète le répertoire de calcul d'origine ; les entrées de rejeu publiées dans replay_inputs sont uniquement des simulations et ne sont pas des données personnelles. Copier les fichiers de la racine du ZIP vers s118/root et conserver les dossiers A à D sous s118. Générer l'inventaire second rejeu avec :

```sh
python s118/root/audit_simulation.py simulation_audit/repo.zip s118/root/INVENTAIRE_SIMULATION.replay.json
python s118/root/independent_review.py
```

Le script d'audit indépendant vérifie des résultats existants et non un recalcul de toutes les expériences. Le graphique peut être reproduit à partir des résultats :
```sh
python s118/root/visualize.py s118/C/public/results.json s118/D/public/result.json s118/root/comparison.svg
```
Les ressources historiques requises pour régénérer certains protocoles sont référencées par les rapports. Ne pas déplacer une réserve vers le développement ni interpréter l'audit comme une nouvelle observation indépendante.
