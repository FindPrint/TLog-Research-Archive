# S83-C — Une mesure physique distingue tendance, résidu et usure réelle

## Résultat principal
**Nouveau banc instrumental réel NASA/UC Berkeley ; 1/6 critères primaires franchi, mais uniquement pour les caractéristiques RAW Ridge face à une baseline de réglages. Aucun critère d'amélioration par retrait de tendance n'est franchi.** Le résidu ne doit pas remplacer le signal mesuré, et le couple tendance+résidu n'améliore pas ici la robustesse. Le monolithe V3.2.7 et la théorie restent intacts.

## 1. Source et mesure indépendante
Goebel et Agogino, *Milling Data Set* (2007), UC Berkeley BEST Lab / NASA PCoE, [catalogue NASA](https://data.nasa.gov/dataset/milling-wear), [archive officielle](https://data.nasa.gov/docs/legacy/mill.zip). SHA-256 de l'archive `de9c8685cb0e07b4f39459dc282b49192a3ad660e9577ff99b68dc9994e35d27` ; source, documentation et version dans SOURCES.md et SOURCE_HASHES.sha256. Aucun précédent du jeu dans les registres et rapports S01–S82 consultés. Licence spécifique non énoncée sur la page NASA : le public ne reçoit ni fichier brut, ni PDF fournisseur, ni série exacte des valeurs VB d'origine (voir disponibilité ci-dessous).

Il s'agit d'expériences de fraisage avec huit réglages de matériau, profondeur et alimentation, répétés sur une deuxième série d'inserts. 16 cas, 167 coupes instrumentées, six signaux (courants AC/DC, vibrations et émissions acoustiques au bâti et à la broche) et 9000 points par canal à 250Hz. Une partie des signaux a subi filtrage et RMS analogiques avant enregistrement : RAW signifie **valeurs livrées**, pas transducteurs sans traitement. L'usure de flanc VB en mm est mesurée après certaines coupes, indépendamment des transformations que nous testons. C'est une autre grandeur physique, pas une cible construite à partir des caractéristiques. La mesure est indisponible à certaines coupes et reste manquante.

DEV : cas 1–8, 73 coupes, 66 VB mesurés (7 absents). HELD : cas 9–16, nouveaux inserts sous les mêmes conditions, 94 coupes, 80 mesures de VB, 14 absentes, huit groupes micro admissibles sur huit. Toutes les coupes HELD sont conservées y compris non annotées. Un seul site et machine, pas une validation multi-site ni une loi indépendante du domaine. L'unité d'évaluation est le cas (trajectoire d'un insert), pas chaque point ni chaque coupe corrélée.

## 2. Contrat observationnel et modèles gelés
Micro : mêmes 384 points par canal (128 historiques + 256 analysés) = 2304 valeurs acquises par coupe, indices fixes 2872–3255. Chaque tendance `b_t` est l'extrapolation locale OLS des 128 valeurs *strictement antérieures*, et chaque résidu `r_t=x_t−b_t`. Pas de retrait de la tendance d'une fenêtre globale ou de prévision utilisant son futur. Temps nominal 11,488–13,020s à intervalle .004 ; évaluation de VB en fin de coupe, pas un horizon temporel général. Aucun label précédent, interpolation de VB, sélection de fenêtre sur la réserve ni transformation du monolithe.

Le comparateur BASE reçoit uniquement DOC, feed, matériau et log(1+index de coupe), tous déclarés ; RAW, RESID, TREND et PAIR (tendance+résidu) ajoutent des caractéristiques simples identiques par canal (moyenne, std, RMS, médiane/IQR, pente, variation entre points, autocorrélation). RAW_HIST est une lecture des 128 points déjà acquis ; RAW_RESID ajoute deux représentations d'un même signal. Tous les modèles ont la même acquisition disponible, support analysé particulier explicité. Il ne s'agit pas d'un deuxième canal acquis ni d'information nouvelle.

Macro (secondaire) : quatre coupes consécutives, 9216 valeurs acquises, estimation OLS de la tendance des caractéristiques sur **les trois coupes strictement antérieures**, résidu à la coupe courante. BASE, RAW_CUR, RAW_HISTORY, MACRO_RESID, MACRO_TREND, MACRO_PAIR. Aucune interpolation historique pour combler un run manquant. La progression d'usure peut elle-même constituer une tendance physique à préserver.

Volet F3 secondaire : V3.2.7 candidate gelée (SHA dans SOURCES.md), 29 champs typés séparément sur RAW et RESID, deux canaux smcAC et AE_table ; les six canaux simples restent disponibles. Total 668 batteries (292 DEV, 376 HELD), 19 372 valeurs de champs (catégorie incluse), 18 692 disponibles et 680 non estimables (statuts conservés), 303/8468 DEV et 377/10904 HELD absentes. Les 29 champs ne sont pas une moyenne de dimensions et aucune dimension physique n'est certifiée ici.

38 modèles (19 branches × Ridge α=10 et ExtraTrees 160 arbres, feuille min=3). Ajustements sur DEV, poids cas équilibrés, standardisation et qualification de dispersion/résolution TRAIN uniquement, représentation catégorielle et masques ; valeurs non estimables ne sont pas inventées (sur le seul plan prédictif, remplissage au centre médian DEV avec indicateur si masque variable). Pas de réentraînement ni sélection en HELD. Les seuils, paramètres, sorties DEV ont été figés avant HELD ; sauvegarde privée du ZIP PREHELD à l'identique avant ouverture (10 entrées, 1 887 968 octets, SHA-256 `1b88cce72c6e70061b2f94214e8f38cae8306200d8b61e64a70620fbea6847ec`). La condition DEV 6 n'a qu'une mesure VB, donc pas de score équilibré global DEV (7/8 évaluables), mais toutes les mesures DEV disponibles ont été utilisées pour les fits tels que définis. La réserve n'a pas été requalifiée.

## 3. Micro : réserve, mêmes huit inserts et 80 cibles mesurées

MAE VB en mm, plus petit = meilleur, moyenne des pertes par cas, équilibrée entre cas (pas moyenne inter-estimateurs) :

| Représentation | Ridge | ExtraTrees |
|---|---:|---:|
| BASE | 0,148625 | 0,165479 |
| RAW | **0,122342** | 0,140811 |
| RAW_HIST | 0,134198 | 0,136650 |
| RESID | 0,126221 | 0,143697 |
| TREND | 0,157327 | 0,149688 |
| PAIR (tendance+résidu) | 0,147850 | 0,142118 |
| RAW_RESID | 0,129229 | 0,138585 |
| RAW29 (secondaire) | 0,140455 | 0,146879 |
| RESID29 (secondaire) | 0,148192 | 0,150984 |
| PAIR29 (secondaire) | 0,161831 | 0,149262 |

Les six contrastes primaires prédéclarés (réduction ≥10 %, ≥.010 mm, huit groupes admissibles, IC95 % bas >0, Holm ≤.05) :

| Ref → candidat | MAE gagnée (mm) | Gain relatif | IC95 bootstrap apparié par cas | p Holm | Porte |
|---|---:|---:|---|---:|---|
| Ridge BASE→RAW | +0,026282 | +17,68 % | [0,015246 ; 0,035236] | 0,046875 | **oui** |
| ET BASE→RAW | +0,024668 | +14,91 % | [0,004070 ; 0,043965] | 0,15625 | non |
| Ridge RAW→RESID | −0,003878 | −3,17 % | [−0,021376 ; 0,013412] | 1 | non |
| ET RAW→RESID | −0,002886 | −2,05 % | [−0,008338 ; 0,000899] | 1 | non |
| Ridge RAW→PAIR | −0,025508 | −20,85 % | [−0,039944 ; −0,009619] | 1 | non |
| ET RAW→PAIR | −0,001307 | −0,93 % | [−0,006369 ; 0,003774] | 1 | non |

Le seul gain est celui des caractéristiques RAW Ridge (7/8 cas favorables, p non corrigée exacte 0,0078125). Il **n'est pas une validation du detrend**. ET/Raw hist gagne localement 0,00416 mm face à RAW et ne faisait pas partie des tests confirmatoires ; Ridge le dégrade, aucun gain transverse. Le résidu seul améliore RAW dans trois cas sur huit avec chaque learner, PAIR dans un cas Ridge et quatre ET. Ajouter F3 à RAW (Ridge −14,80 % de gain et ET −4,31 %), RESID (−17,41 % et −5,07 %) et PAIR (−9,46 % et −5,03 %) dégrade le score dans les deux familles et reste descriptif. Les six tests corrigés sont finis et le résultat d'adoption global est **false**.

### Témoin C8 hors support
Les sorties restent expérimentalement exploratoires. 50/94 coupes ont au moins une caractéristique RAW hors min/max DEV, 53/94 RESID et 66/94 PAIR. Cas 12 coupe 1, **VB non mesuré** : Ridge RAW 4,359mm (35 caractéristiques hors support), RESID 5,506mm (23), PAIR 4,089mm (56), alors que ET prédit 0,025–0,039mm. Il ne faut ni transformer cette divergence en preuve d'usure, ni certifier la petite prédiction ET faute de vérité. La coupe est exclue du score uniquement parce que la cible manque, pas sur l'erreur ou l'amplitude. Les prédictions excessives et négatives non physiques ne sont ni écrêtées ni effacées. On a un compteur OOD, **pas encore une porte d'abstention prédictive validée**. Ce témoin est précisément pourquoi la qualification doit accompagner le calcul sans déclarer automatiquement le résidu « meilleur ».

## 4. Macro : préservation de trajectoire et limites
67/94 coupes avec historique contigu valide, 60 VB observés sur ce support. Les cas 14 et 16 n'ont chacun que 2 cibles macro, sous le minimum préfixé de 3. Il y a donc **6/8 groupes macro évaluables**, pas de MAE global macro ni de comparaison généralisée. On conserve les résultats par cas. Sur ces six groupes, MACRO_RESID améliore RAW_CUR dans 2/6 (Ridge) et 1/6 (ET) ; MACRO_TREND améliore RAW_CUR dans 5/6 Ridge mais 2/6 ET ; MACRO_PAIR dans 4/6 Ridge et 2/6 ET. Une tendance lente peut porter de l'information et son élimination n'est pas neutre, mais ces résultats partiels ne démontrent ni un gain robuste ni une cause physique. Les cas à historique insuffisant n'ont pas été interpolés.

## 5. Audit et rejeux
- 6/6 contrôles logiciels sur affine, constantes grande amplitude, suffixe, causalité stricte, translation et lacunes.
- **28 696 assertions indépendantes**, lecture de source et cibles avec distinction des absences, empreinte du support, régression historique OLS indépendante, statistiques simples, F3 668 batteries structurellement vérifiées, qualifications de prétraitement, évaluation des coefficients/arbres gelés sans refit et scores/contrastes/IC/signes/Holm. F3 n'est pas ici une seconde réimplémentation des 29 estimateurs.
- Maximum d'écart de recalcul statistiques 5,33×10⁻¹⁵, de prédiction gelée 1,78×10⁻¹⁵.
- **7/7** fichiers originaux DEV et HELD (mesures, fit DEV, prédictions, résumés) identiques à l'octet près en rejeu 2→1 travailleurs, OpenBLAS/OMP 1. Version Python/NumPy/SciPy/sklearn dans environment.json, hashes dans replay_verification.json.
- La projection publique a retiré exclusivement les champs exacts `vb_mm` de tous les résultats coupe par coupe ; aucun score ou paramètre modifié. Les figure publiques [held_predictions_public.png](held_predictions_public.png) et [held_case_scores.png](held_case_scores.png) représentent prédictions gelées, cibles absentes et scores agrégés sans republier la série de labels d'origine. La figure complète et sorties dérivées avec VB sont dans l'archive privée distincte et **aucun fichier tiers MAT/PDF n'est copié**, source épinglée indépendamment.

## 6. Reproduction et lecture humaine
Le manifeste `MANIFEST.sha256` couvre tous les fichiers publics. Le `FIT_FROZEN.sha256` et `replay_verification.json` documentent les empreintes des sorties scientifiques complètes, y compris celles **absentes en public pour respect des droits** ; pour reproduire, exécuter en dossier isolé local, source officielle vérifiée automatiquement, monolithe exact mode opt-in lecture.

```sh
sha256sum -c MANIFEST.sha256
sh reproduire.sh /chemin/vers/TLog_V3_2_7_Universel_Candidate.py
```

Le script télécharge si nécessaire l'archive NASA autorisée publique et le monolithe depuis release officielle, vérifie SHA, et recrée localement les résultats complets (dev_full_replay/, held_full_replay/) dont 7 empreintes sont contrôlées. Le jeton indiqué dans le script est uniquement un rejeu de la réserve désormais ouverte, jamais un changement de critères. Pour l'audit indépendant, dans une copie locale isolée du paquet, renommer les répertoires reconstruits en dev et held après avoir préservé les répertoires de projection (ou recopier audit.py, plot.py et raw/mill.mat dans un dossier contenant ces noms), puis `python audit.py --split both`; le script écrit audit.json. Aucune valeur VB n'est induite à partir de nos variables, aucune cible future imputée, aucun résultat de modèle remis à l'échelle après HELD.

## Conclusion scientifique
La tendance et les résidus représentent deux vues d'une même mesure qui peuvent se compléter ou dégrader l'analyse; les résultats sur l'usure mesurée ne justifient pas de retirer automatiquement la tendance. Le véritable résultat local est la valeur des caractéristiques originales simples face aux seuls réglages, et le témoin hors support exige une prudence supplémentaire. La limite d'observabilité macro et les résultats négatifs F3 comptent autant que le gain local. C7/C8, mesure et interprétation du mécanisme doivent rester distinctes. Rien de ce banc n'établit une dimension spatiale effective universelle, un régime physique ou un effet causal de la dérive; il teste seulement la prédictivité d'un prétraitement explicite à support égal et sur des groupes retenus.
