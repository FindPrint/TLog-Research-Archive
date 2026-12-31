# S36-R — Ensembles compatibles sur une calibration réelle de température
## Provenance et limites
Source primaire de données : Janne Erik Torvela, University of Oulu, [nested_chamber_calibrate](https://github.com/JTorvela/nested_chamber_calibrate/tree/5d4454c31f01f53b00e375eccb74f92336bc7df6). CSV public du dépôt, licence CC BY 4.0, SHA256 6d1e225242f7448e51c2ef511a5519975566f3f44f97cc724f94646bf4057338. Le fichier source de calibration décrit une référence Vaisala TMP1, des DS18B20 et des paliers de chambre contrôlés. Données manuellement tronquées au régime établi; 135 capteurs, 21 paliers, 400 lignes par palier, pas nominal 5s, localement 4–6s. La référence est indépendante du DS18B20 mais certificat et incertitude précis non fournis. Ce dépôt auteur n’apporte pas un article publié vérifiable (DOI placeholder). La température de la consigne est fournie au modèle, la référence non. Aucune injection, aucune panne simulée dans ce banc. Les labels sont écarts à la consigne et écarts relatifs à la référence, à 0,5°C illustratif, non une attribution causale ni spécification universelle. La chambre, les paliers et les groupes capteurs sont partagés au sein de la phase; indépendance statistique et échangeabilité non présumées.
Budget fixe 256 lectures (128 cible et 128 autre capteur du même groupe). Dispositifs cibles/compléments et paliers disjoints entre phases, pas de choix d’événement après vérité. Aucun point manquant compacté, aucune interpolation. Référence conservée séparément. Groupe de capteurs n’est pas une installation distincte; mêmes conditions environnementales. Les modèles ne voient ni ID, groupe, index du palier ni temps absolu.
- train: 180 cas, 20 dispositifs, 9 paliers, groupes ['g0', 'g1'], nominal [-30.0, -25.0, -20.0, -3.0, -1.0, 0.0, 10.0, 15.0, 20.0].
- cal: 60 cas, 10 dispositifs, 6 paliers, groupes ['g2'], nominal [-15.0, -10.0, 1.0, 3.0, 25.0, 30.0].
- held: 120 cas, 20 dispositifs, 6 paliers, groupes ['g3', 'g4'], nominal [-40.0, -7.0, -5.0, 5.0, 7.0, 40.0].
Comptes de quatre hypothèses (normal/instrument relatif/écart physique/seuils combinés) train [102, 18, 45, 15], calibration [40, 0, 20, 0], réserve [61, 19, 40, 0]. Aucun exemple I ou combiné sur calibration; aucun combiné en réserve. C’est une limite majeure du transfert de calibration par label, non une preuve de détecteur de panne universel.
## Résultats des ensembles
| Règle | Exclus vrais /120 | taille moyenne | vides | singleton | erreur singleton | risque singleton | ensemble complet |
|---|---:|---:|---:|---:|---:|---:|---:|
|simple/0.2/case|23|1.358333|0|77|22|0.285714|0|
|full/0.2/case|22|1.441667|0|71|20|0.281690|0|
|simple/0.2/device|0|2.066667|0|12|0|0.000000|0|
|full/0.2/device|5|2.200000|0|14|3|0.214286|1|
|simple/0.2/event|0|2.083333|0|11|0|0.000000|0|
|full/0.2/event|4|2.366667|0|10|2|0.200000|3|
|simple/0.2/both|0|2.083333|0|11|0|0.000000|0|
|full/0.2/both|4|2.366667|0|10|2|0.200000|3|
|simple/0.2/both/ood_guard|0|2.758333|0|6|0|0.000000|40|
|full/0.2/both/ood_guard|3|2.916667|0|6|1|0.166667|42|
|simple/0.1/both|0|4.000000|0|0|0|NA|120|
|full/0.1/both|0|4.000000|0|0|0|NA|120|
|simple/0.3/both|0|2.041667|0|14|0|0.000000|0|
|full/0.3/both|5|2.183333|0|15|3|0.200000|1|
|envelope_intersection/0.2/both|19|1.675000|0|39|6|0.153846|0|
|envelope_union/0.2/both|13|2.191667|0|16|0|0.000000|2|
|envelope_intersection/0.2/case|19|1.500000|0|60|10|0.166667|0|
|envelope_union/0.2/case|16|1.750000|0|43|4|0.093023|0|
|all|0|4.000000|0|0|0|NA|120|
**Lecture primaire** : le simple groupé couvre empiriquement les 120 vérités avec des ensembles moyens de 2,083 hypothèses, mais seulement 11 décisions singletons exactes. Enrichir TLog élargit les ensembles à 2,367, exclut quatre vérités et commet deux erreurs parmi dix singletons. Les quatre portes gelées échouent. La calibration par ligne semble plus résolutive mais produit 23 exclusions simple (22 enrichi) et 22 erreurs singletons (20 enrichi). Ne pas confondre nombre de fenêtres avec unités indépendantes. Au seuil alpha=.1, le rang groupé palier excède les six maxima cal disponibles : ensembles complets partout. Ce résultat vacu est correct pour cette règle, non un succès de décision.
**Enveloppes empiriques** : q groupé .421512°C, intersection de deux contraintes supposées exclut 19 vraies hypothèses, union en exclut 13; toutes ces exclusions sont situées dans les 40 cas nominal hors du domaine train (–40/+40), cohérent avec rupture de support, sans prouver une cause. Enveloppe non vide n’implique jamais vérité incluse. Ici aucune règle principale n’émet d’ensemble vide; les exemples analytiques du fichier audit valident le traitement vide contre complet, sans fabriquer un problème hors modèle réel. Les intervalles utilisent des résidus observés, **pas des bornes métrologiques garanties**. La garde nominale hors support agrandit 40 ensembles, quatre hypothèses conservées; elle ne transforme pas l’écart hors domaine en panne.
**Ambiguïté** : 26 cas où les deux capteurs s’accordent à 0,125°C et la cible diffère de la consigne d’au moins 0,5°C. Les ensembles groupés simple et enrichi gardent toutes les vérités de ce sous-groupe; les enveloppes en excluent sept. Il ne s’agit pas d’une preuve d’indiscernabilité structurelle par égalité des traces. Exemple purement analytique : pour deux lectures a=b=1°C au-dessus de la consigne nulle, une référence r=1 implique P=1/I=0, r=0 implique P=0/I=1. Sans référence ou hypothèse sur biais commun les deux sont compatibles. Dans le banc réel, la référence tranche seulement selon le seuil défini, pas la cause du désaccord.
| Sous-groupe | cas | simple groupé exclusions | enrichi groupé exclusions |
|---|---:|---:|---:|
|ambiguous_observable|26|0|0|
|nominal_ood|40|0|1|
|near_boundary|43|0|3|
Proximité frontière ±.0625°C seulement analyse descriptive postscore, pas IC TMP1 ni exclusion du résultat primaire.
## Seuils et qualité de calibration
- simple alpha 0.1: both=inf, case=0.765519, device=0.878618, event=inf
- simple alpha 0.2: both=0.878618, case=0.684014, device=0.875551, event=0.878618
- simple alpha 0.3: both=0.870262, case=0.612021, device=0.870262, event=0.701817
- full alpha 0.1: both=inf, case=0.879779, device=0.947820, event=inf
- full alpha 0.2: both=0.947820, case=0.773336, device=0.931043, event=0.947820
- full alpha 0.3: both=0.928471, case=0.666651, device=0.928471, event=0.894842
Enveloppe quantiles {'0.1': {'both': None, 'case': 0.3911725000000015, 'device': 0.4215119999999999, 'event': None}, '0.2': {'both': 0.4215119999999999, 'case': 0.30151200000000067, 'device': 0.4215119999999999, 'event': 0.4215119999999999}, '0.3': {'both': 0.4215119999999999, 'case': 0.22012900000000002, 'device': 0.4215119999999999, 'event': 0.3911725000000015}}. Aucun recalage sur la réserve. Les seuils utilisent les scores vrais sur calibration, et le maximum de maxima dispositif et palier; la validité conformale théorique nécessiterait une échangeabilité non garantie dans cette scission ordonnée. Pas de garantie population à 80% ni 90%.
## Diagnostics et ablations
87 modèles/ablations : ajouts/retraits blocs, 29 ajouts/retraits champs bruts, masques des quatre classes, axes et remplacement ancre Tlog. Toutes variantes figées; effets descriptifs sans sélection selon réserve. Tlog n fixe redondant; le retrait de champ ne constitue pas retrait de mesures physiques ni suppression/recalcul de toutes interactions de cette classe; influence LOO recalculée séparément dans signatures.
355 batteries distinctes / 720 références, 720 axes orientés référencés. Champs 10295, observés non-None 8223, ancres [330, 330, 227, 8], contrastes valides 1604/4260, LOO valides 4421. Diagnostics qualifiés [330, 355, 330, 355]. Une disponibilité logicielle ne certifie pas une dimension physique. Quantification DS18B20 déclarée nominalement, résolution mathématique effective inconnue des valeurs nettoyées.
F1/F2 : flux 0, [0, 48], F1 constant, F2 constant; B=3, aucune preuve de rupture sur données tronquées.
F1/F2 : flux 0, [40, 88], F1 saturation, F2 indéterminé; B=3, aucune preuve de rupture sur données tronquées.
F1/F2 : flux 0, [80, 128], F1 saturation, F2 indéterminé; B=3, aucune preuve de rupture sur données tronquées.
F1/F2 : flux 1, [0, 48], F1 saturation, F2 indéterminé; B=3, aucune preuve de rupture sur données tronquées.
F1/F2 : flux 1, [40, 88], F1 saturation, F2 pas de plateau; B=3, aucune preuve de rupture sur données tronquées.
F1/F2 : flux 1, [80, 128], F1 saturation, F2 pas de plateau; B=3, aucune preuve de rupture sur données tronquées.
## Reproductibilité
Source CSV non embarquée : fetch.sh épingle le commit et vérifie SHA256; tranches X,Y et registres sont inclus. Rejeu extraction, modèles, scores et probabilités/ensembles hors référence. Paliers et tous IDs capteurs (incluant les pairs) disjoints vérifiés. Deux batteries et quatre axes directs sélectionnés rejoués; panneaux F1/F2 non rejoués. Test structurel trois intervalles (vide, complet, singleton), pas découverte physique. Le moteur V2.5.4 n’est pas modifié.
{'axis_recomputed': 4, 'extraction_exact': ['source_manifest.json', 'rows.json', 'ledger.json', 'X.npy', 'Y.npy'], 'interval_examples': 3, 'native_recomputed': 2, 'no_reference_models': 87, 'no_reference_sets': 124, 'numpy': '2.3.5', 'pandas': '2.2.3', 'panel_replayed': False, 'phase_group_disjoint': True, 'poisoned_held_reference_lock_exact': True, 'python': '3.12.16 (main, Dec  8 2026, 22:30:23) [Clang 23.1.3 ]', 'replay': {'LOCK.json': '028f34b43d387143a610676aa3d0080b650965c019b049a0056c3e17bc906872', 'predictions.json': '3980c685910c4dd5d1e1f5f0dc7ef97541660665f6b53940703bcc3636fead57', 'results.json': '88e2d246127bbc98210d87294501ab28da6dd61a5cb81cbfe09c9cefff9340ab'}}
Portes S36 : {'coverage': False, 'exclusion_no_increase': False, 'risk': False, 'size_gain': False}. **Aucune adoption** : la qualification d’ensembles préserve l’incertitude et certaines exclusions mais ne démontre pas une supériorité statistique ou opérationnelle de TLog sur ce banc. Ne pas transformer ensemble multiple en nouvelle classe fondamentale.
