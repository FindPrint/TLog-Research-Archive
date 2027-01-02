# Rejeu S119 — arborescence et contrats
Conserver la version publique V3.6.0 du tag S117, vérifier SHA-256 4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a. Les scripts des cinq domaines documentent la commande, les environnements, les graines et les chemins requis. Ne pas mélanger les réserves DEV/CAL/HELD, ne pas redistribuer de source externe non qualifiée. Les données d'expérience sont entièrement synthétiques.

Le ZIP public contient les gros JSON et les données générées qui ne sont pas stockés dans Git. Après extraction dans un répertoire neuf, vérifier le SHA du ZIP et le manifeste interne SHA256SUMS.txt. Les rapports et manuels se trouvent sous A, B/public, C/public, D/public, E/public ; les fichiers de contrôle de coordination sont à la racine. Pour rejouer les scripts d'audit selon leur disposition originale, utiliser un répertoire local :

```text
rejeu/
  s119/
    A/            # dossier A
    B/public/     # dossier B/public
    B/private/    # copier B/replay_inputs (données générées)
    C/public/
    C/private/    # copier C/replay_inputs (données générées)
    D/public/
    D/private/replay_R1/ # copier D/replay_inputs
    E/public/
    E/private/    # copier E/replay_inputs (données générées)
    root/         # fichiers de racine du ZIP
```

Le mot private dans les scripts originaux est le nom du dossier de calcul, pas un statut juridique des observations synthétiques publiées. Aucun fichier CWRU, Ottawa, XJTU-SY, IMS ou MIMII n'est retransmis. Les entrées des simulations sont intégralement déclarées.

Banc F, sans dépendance numérique : `python s119/root/certificates.py s119/root/certificates_replay.json` puis comparaison exacte avec certificates.json. Le script d'audit indépendant produit une partie des vérifications de A,C,E,F (les contrôles D sont détaillés dans le rapport de revue). Les protocoles et les manifestes des agents donnent les scripts de reproduction. Le temps réel A reste une mesure de la machine utilisée, pas un fichier scientifique à reproduire bit-à-bit sur toute architecture.

Graphique de coordination : `python s119/root/visualize.py s119/A/timing_raw.json s119/E/public/results.json s119/root/comparison.png`. Il explique deux résultats distincts ; il n'est pas utilisé comme caractéristique d'apprentissage.
