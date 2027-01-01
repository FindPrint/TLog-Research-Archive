# Provenance et qualification S107-B

- Helwig N., Pignanelli E., Schütze A. (2015), *Condition monitoring of hydraulic systems*, UCI Machine Learning Repository, DOI [10.24432/C5CW21](https://doi.org/10.24432/C5CW21), [fiche officielle](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems), licence CC BY 4.0.
- Téléchargement officiel : [ZIP UCI](https://archive.ics.uci.edu/static/public/447/condition%2Bmonitoring%2Bof%2Bhydraulic%2Bsystems.zip).
- Méthodes du banc : Helwig, Pignanelli et Schütze, *Condition Monitoring of a Complex Hydraulic System Using Multivariate Statistics*, IEEE I2MTC 2015, [DOI 10.1109/I2MTC.2015.7151267](https://doi.org/10.1109/I2MTC.2015.7151267) (citation du fournisseur ; article intégral non utilisé dans ce banc).
- L'éditeur décrit un seul banc expérimental, 2 205 cycles de charge de 60 secondes, quatre états imposés avec gravités graduées, matrices de signaux bruts et fichier d'annotations `profile.txt`. Les lignes de matrice correspondent au numéro du même cycle. `description.txt` indique PS1/PS2 pression en bar, 100 Hz ; `documentation.txt` indique des mesures prises au même instant respectivement du cycle. Le protocole n'utilise que les deux voies à même cadence. Aucun horodatage matériel ou étalonnage indépendant de phase n'est délivré dans ces matrices. Aucune prétention à une simultanéité vérifiée à la sous-période.
- Les conditions de vanne (73 versus 100) sont les annotations expérimentales de réglage, non des classes dérivées des estimateurs. Leur procédure de calibration indépendante n'est pas reproduite ici. La flag de stabilité sert seulement à l'éligibilité, pas aux prédicteurs. Les taux, variables cibles, capteurs virtuels et autres colonnes du profil ne sont jamais insérés dans les caractéristiques.
- Le fichier `documentation.txt` indique que la classification de la vanne était déjà facile dans les méthodes publiées du fournisseur; une précision élevée n'est pas une découverte. Les trois réglages de nuisance servent à former des groupes disjoints avec les deux classes équilibrées. Ces groupes ne constituent pas des dispositifs indépendants ou des sujets, et une dépendance globale du banc et de l'ordre de collecte persiste.
- `fetch_source.py` et `convert_local_csv.py` permettent au lecteur de récupérer et convertir localement une ligne de cycle des deux voies nominalement synchrones. Aucun CSV, signal brut, index individuel ou paramètre de modèle sérialisé n'est redistribué. Le résultat public ne contient que statistiques agrégées et empreintes.

Empreintes des documents internes de l'archive utilisée :
- `description.txt` : a115e362976a4532bc7d28c471caa257514584bb3f4f6f06f760ca1236761a63
- `documentation.txt` : 9fe5ce23d5b850df9bf38335588aa98601475b42b7551d10e84b1d075f7b62b4

Archive complète SHA-256 : `24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2`. Les empreintes des trois matrices consommées figurent dans `results.json`.
