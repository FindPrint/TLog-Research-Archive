# S120-B — Pourquoi et quand les estimateurs réagissent-ils ? Préfixes et interventions contrôlées

Banc exclusivement synthétique, distinct de S119. La question est la réaction à une perturbation programmée, non la preuve d'un régime physique universel. Le moteur V3.6.0 R2 reste à l'empreinte originale ; les 29 champs sont tous sollicités avec leurs statuts. Aucun moyenne inter-ancres, ni remplacement des champs ou de la théorie.

## Dispositif

30 groupes indépendants, 15 DEV (dont 5 CAL) et 15 HELD, cinq mondes appariés chacun. Trois conditions équilibrées : AMP (amplitude du même conducteur multipliée par 2,5), ORDER (inversion de l'ordre dans chacun des blocs de 48, même multiensemble, séquence préprogrammée), AR (changement ciblé d'autocorrélation de .35 à .85, innovations comparables). Deux flux X/Y, contrôle indépendant Z∈{-1,+1} qui inverse la réponse, axe temporel de 384 acquisitions. Les cas D/R représentent respectivement la direction physique X→Y ou Y→X. H est une cause latente et I un capteur qui reproduisent **strictement** les observations de D sans son effet physique direct. N est le témoin sans perturbation. Le précurseur commence à t=192, la réponse à t=240.

Le calcul à la coupure **exclusive 240** ne voit aucune valeur du flux réponse après son événement. À 192, aucun précurseur n'est disponible. Les coupures 288 et 384 servent à un diagnostic descriptif après l'événement, pas à une prédiction anticipée. Les fenêtres de 48, 96, 192 se terminent à la coupure déclarée et ne comprennent jamais d'acquisition future. Le contexte permuté est un témoin non utilisé pour la prédiction. Le contraste apparié à N (différence de différences pré/post) mesure une perturbation sur le même bruit exogène dans un simulateur ; il ne peut pas être transposé comme une mesure contrefactuelle observée dans un système réel.

Les quatre familles d'estimands C2/C3/C5/C6, 15 sous-ensembles et 29 ajouts individuels sont comparés en CAL à 240, jamais choisis sur HELD. À chaque autre coupure, seuls les modèles de comparaison déclarés et la variante choisie sur CAL 240 sont réappris sur leur propre DEV ; aucun transfert d'un scaler ou poids calculé sur le futur. Ce rejeu rétrospectif de la variante sélectionnée à 240 ne constitue pas un modèle effectivement déployé à 192. C1 amplitude/confinement et C4 réponse/lag sont des témoins du BASE. C7 nuls, C8 qualification, C9 métrologie/résolution et C10 acquisition restent des rôles de qualification candidats, non des familles historiques forcées. Pas de lecture TLog comme une dimension physique ou de référence 4 validée.



## Résultats de métrologie — perturbation appariée et raison du changement

150 mondes, 9 600 demandes sémantiques de batteries, 278 400 slots de champs, 1 470 batteries distinctes calculées par cache exact. Vérifications : 60 alias multi-préfixes exhaustifs, 30 paires D/N exactement identiques avant le précurseur, 30 absences de réponse avant t=240, 40 préservations exactes du multiensemble ORDER et 30 interventions appariées.

Le contraste ΔΔ=(post−pré) sous perturbation − (post−pré) sous témoin N est égal à la différence des deux mesures postérieures dans les 685 cas numériques comparables, puisque les préfixes sont identiques par construction. Les différences résolues utilisent un seuil local de 32 ULP, qui qualifie ici le calcul flottant, **pas** l'incertitude d'un instrument réel.

| Perturbation / flux physique D | Hausse | Baisse | Δ sous résolution numérique | Indisponible | Comparaisons catégorielles |
|---|---:|---:|---:|---:|---:|
| AMP / X | 0 | 0 | 116 | 24 | 5 |
| AMP / Y | 65 | 46 | 4 | 25 | 5 |
| ORDER / X | 11 | 14 | 90 | 25 | 5 |
| ORDER / Y | 59 | 52 | 4 | 25 | 5 |
| AR / X | 48 | 62 | 1 | 29 | 5 |
| AR / Y | 50 | 56 | 9 | 25 | 5 |


- **AMP X** : sur 116 mesures numériques conjointement disponibles, **aucune variation résolue** malgré le changement réel d'amplitude ×2,5. Les cinq lectures catégorielles restent à vérifier séparément ; 24 entrées sont indisponibles. C'est une propriété de l'invariance d'échelle de la batterie F3 normalisée sur ces supports, non une absence de changement du flux brut. Le témoin C1 amplitude/SD du BASE est complémentaire parce qu'il mesure précisément ce que la normalisation efface. Le flux Y répond selon le mécanisme et montre des hausses et baisses ; il ne doit pas être assimilé au même estimateur appliqué à X.
- **ORDER X** : la permutation par inversion de l'ordre préserve le multiensemble, mais 25 différences numériques sont résolues dans les cinq groupes réservés. 11 augmentent, 14 diminuent. Beaucoup de champs restent invariants (par exemple des estimateurs fondés sur des agrégats ou des quantités invariantes par retournement), ce qui n'autorise pas à inventer un ordre. Ce monde est une chronologie programmée explicitement connue ; il pourrait aussi représenter un artefact de réordonnancement. L'ancre ne suffit pas à départager ces deux interprétations.
- **AR X** : le changement de mémoire produit 48 hausses et 62 baisses résolues. Sur 5/5 groupes HELD, Higuchi baisse (delta médian −0,3044), InformationD1 baisse (−0,6312), Levina–Bickel augmente (+0,9749), TwoNN augmente (+1,4042), SpectralBeta augmente (+1,0050), tandis que SpectralDimensionBruteInfo baisse mécaniquement (−0,5025). Les directions de réponses de mesures différentes ne sont pas contradictoires en elles-mêmes : le mécanisme de génération est un changement de corrélation, pas une variation déclarée d'une unique dimension physique.

Les 174 tests exacts de signe bilatéraux sont tous conservés, y compris les refus (p=1), avec Holm global. **0/174** passent. Avec seulement cinq groupes HELD par type, le plus petit p bilatéral possible est 2/2⁵=0,0625, au-dessus de 0,05 même avant correction. Le test est donc délibérément un contrôle exploratoire de directions et de métrologie; il ne peut certifier les réponses des estimateurs. Une nouvelle réserve plus grande est indispensable pour confirmer les motifs apparemment systématiques. Les 174 p-values et leur correction sont recalculées indépendamment dans l'audit.

Les identités historiques sont exactes sur les batteries uniques : Hurst=2−DFA_Dim 1 470/1 470 et SpectralDimensionBruteInfo=(5−SpectralBeta)/2 1 470/1 470 ; SpectralDimension égale la brute dans les 61/61 cas conjointement disponibles, les 1 409 autres étant non conjointement disponibles. Résidu maximal 0. Les oppositions expliquées par ces identités doivent être comptées séparément : par exemple AR X, 582 oppositions résolues, dont 10 correspondent aux identités listées ; AMP Y, 583 dont 10 ; ORDER X, 29 dont 5. Les autres oppositions ne sont pas automatiquement indépendantes : elles portent sur même signal, perturbation et calculs potentiellement partagés. Aucun changement du registre historique.

## Causalité et cascades

La pente conditionnelle XZ→Y du monde D est médiane −0,0121 à 192, +0,0101 à 240 (aucun point de réponse disponible), +0,5312 à 288 et +0,8536 à 384. La pente après permutation de Z reste proche de zéro (−0,0215 à 384), et le contexte/collider nul conditionné produit −0,4905 contre +0,00073 sans conditionnement. H et I reproduisent parfaitement ces réponses observationnelles. Les contrôles do() sur l'activation du conducteur produisent l'effet ±0,9 dans D/R et la mesure I reproduit celui-ci malgré un effet physique latent nul. Le témoin d'acquisition C10 doit spécifier une mesure de référence ou une perturbation de capteur proposée indépendamment des réponses observées; le simulateur connaît ces contre-factuels, pas un système réel.

Le délai vrai est de 48 points, un bloc. Les premières traversées par champ aux seuils calibrés sur N ne permettent pas une reconstruction fiable, et la couverture est faible :

| Monde | Paires même champ complètes /435 | X avant Y | Y avant X | Égalités | Lag +1 | Lag −1 |
|---|---:|---:|---:|---:|---:|---:|
| D | 22 | 9 | 6 | 7 | 1 | 4 |
| R | 16 | 1 | 9 | 6 | 0 | 2 |
| H | 22 | 9 | 6 | 7 | 1 | 4 |
| I | 22 | 9 | 6 | 7 | 1 | 4 |
| N | 16 | 3 | 9 | 4 | 1 | 7 |


D : seulement 22/435 paires complètes, 1/22 retard orienté correct et 4/22 mauvaise orientation −1. H/I exacts ; N présente de tels événements dans les deux directions (sept −1). La démonstration de mécanisme causal exige plus que l'ordre de traversée d'indicateurs corrélés.

## Modèles : prédiction à partir du précurseur, diagnostic ultérieur

Brier réservé, plus bas est meilleur. Le tableau de la coupure 240 (absence de la réponse à anticiper) compare BASE, BASE+29, DEP_PRUNED et la variante CAL sélectionnée. Les 46 variantes CAL et les scores HELD conservés à chacune des quatre coupures sont archivés en JSON.

| Cible | Modèle | BASE | +29 | DEP_PRUNED | Sélection CAL : Brier HELD |
|---|---|---:|---:|---:|---|
| OBS_X | ET | 0.123845 | 0.099343 | 0.097845 | IND_Higuchi: 0.102223 |
| OBS_X | LR | 0.113062 | 0.108944 | 0.104691 | C2+C5: 0.093431 |
| OBS_Y | ET | 0.170011 | 0.165191 | 0.161458 | IND_LocalPCA: 0.201463 |
| OBS_Y | LR | 0.182068 | 0.186720 | 0.176534 | IND_Petrosian: 0.179080 |
| PHYS_X | ET | 0.123845 | 0.099343 | 0.097845 | IND_Higuchi: 0.102223 |
| PHYS_X | LR | 0.113062 | 0.108944 | 0.104691 | C2+C5: 0.093431 |
| PHYS_Y | ET | 0.152208 | 0.152293 | 0.152636 | IND_LocalPCA: 0.155703 |
| PHYS_Y | LR | 0.155110 | 0.176001 | 0.175278 | IND_Petrosian: 0.159328 |


À 240, l'addition de tous les champs n'améliore pas les deux prédicteurs de réponse physique Y. À 384, ET BASE ≈0,1336 est proche de la borne 2/15=0,13333 pour D/H/I observés identiques dont un seul positif physique. Les données observables peuvent devenir très prédictibles une fois la réponse observée (ET Brier BASE ≈0,0027 sur OBS_Y à 384), mais une lecture après événement ne prédit pas la réponse avant la mesure. La suppression des champs algébriquement redondants et la conservation de leurs masques changent la géométrie de régularisation sans fournir un gain stable universel. PHYS_X et OBS_X sont identiques en construction R ; l'absence d'alias inverse R dans ce catalogue rend cette comparaison non informative sur une généralisation causale.

Le volet S119 avait trouvé des retards observables avec le contexte déclaré, tout en conservant les alias causaux. S120 montre en plus **pourquoi** la réponse d'un estimateur peut être nulle : un changement d'amplitude AMP indépendant de la structure normalisée peut être réel sans déplacer les 29 champs. Le déplacement d'un estimateur dépend donc de la propriété qu'il mesure, de l'échelle temporelle, de l'instrument et du contexte; la bonne réaction d'une famille ou un contraste opposé n'autorise pas une prédiction universelle. Conserver les comparateurs simples, les 29 champs séparés, leur contrat et les mesures complémentaires ; ne pas repondérer une famille sur ces faibles effectifs.

## Audit externe et reproduction

Le script utilise le monolithe R2 et le helper public S116-D identifiés dans le JSON.

```sh
python run.py --core TLog_V3_6_0_Universel_Candidate.py --s116-code /chemin/S116/D/run.py --output result_replay.json --private-output derived_replay.json
python audit.py --result result_replay.json --derived derived_replay.json --core TLog_V3_6_0_Universel_Candidate.py --output audit_replay.json --raw-output raw_synthetic_replay.npz
```

Le programme indépendant audit.py reconstruit les récurrences et signaux synthétiques, contrôle 3 600 SD de préfixes, 522 champs F3 recalculés directement, l'égalité des observations, les 174 tests exacts de signe et 174 corrections Holm. Les signaux bruts synthétiques sont archivés séparément sous forme NPZ (X,Y,Z par monde) avec empreinte dans audit.json. Aucune donnée de patient ou de tiers. Pas de nouvelle dimension physique démontrée, pas de mise à jour logicielle conseillée sur la base de ce seul banc.

Deux exécutions intégrales indépendantes reproduisent exactement le résultat et les dérivés. Deux audits indépendamment exécutés reproduisent aussi le JSON d'audit et le NPZ synthétique brut à l'octet près. Le cache propre à chaque exécution est reconstruit.
