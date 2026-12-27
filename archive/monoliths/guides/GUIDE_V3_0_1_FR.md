# TLog V3.0.1 — candidature technique, monolithe universel autonome
Ce fichier est l'unique candidat actif de S47. Les anciens monolithes restent des références historiques dans les archives, en particulier V3.0.0 (SHA-256 c8f2169e5b5c3f1e3625e4b251e9def2dc8ec82387f9ee764641f2fc4716b9df). Le fichier est lisible sans code compressé, sans exécution dynamique, sans dépendance à un ZIP ni second script. Python 3.10+, NumPy et SciPy; option legacy avec dépendances scientifiques déclarées séparément.
 
## Nouveauté
Qualification conservatrice *non-estimable* de Levina–Bickel lorsque la dimension brute est >4 fois la dimension ambiante et les rapports logarithmiques des rayons sont simultanément en conflit avec l'hypothèse locale. Ce multiplicateur est une règle heuristique explicite de qualification, **pas un plafond imposé à la dimension, pas le seuil d=4 de T_log, pas une loi théorique ni une preuve de stabilité**. Si le garde déclenche, aucune valeur de remplacement n'est inventée; le diagnostic conserve la valeur brute et la raison dans l’API détaillée, et dans les sorties nuage native brute/standardisée et Voie 3 typée correspondantes. Le registre 29 champs, C1–C4, les deux textes théoriques, F1/F2/F3, les autres algorithmes et la branche historique gelée sont conservés. Le fallback local de voisinage, les nouvelles segmentations et les nouveaux nuls restent des expériences séparées: aucune adoption d'un détecteur de ruptures ni carte de causalité.

## Exécution
```bash
python TLog_V3_0_1_Universel.py --verify
python TLog_V3_0_1_Universel.py --selftest-unified
python TLog_V3_0_1_Universel.py --self-test
python TLog_V3_0_1_Universel.py --capabilities
python TLog_V3_0_1_Universel.py --help-all
python TLog_V3_0_1_Universel.py --f3 --help
```
Les tests de code ne sont pas une validation de la théorie physique. Les quatre classes sont des groupes de signatures et C4 des témoins à qualifier. Pour les données, respecter continuité et support, ne pas conclure à un régime à partir d'une seule mesure dimensionnelle.

## Expériences
Tout le laboratoire S47 est séparé. Voir les protocoles, scripts, manifestes, rapports francophones, résultats négatifs et instructions de rejeu. Après extraction du ZIP cumulatif, préparer le chemin des originaux avec `python S47/root/prepare_s47_experiments.py`. Ce helper ne télécharge rien et vérifie le SHA-256 de V3.0.0 avant copie; il n'est pas requis pour exécuter le monolithe.
