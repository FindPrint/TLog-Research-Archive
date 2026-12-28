# S82-C — Mesures physiques : dispersion à un site réel, vérification de la calibration conditionnelle

**Statut : expérience sur données publiques instrumentales, non une simulation. Aucun critère global franchi, aucune calibration de la dimension critique physique, aucune modification du monolithe.** La comparaison est locale sur un terrain et deux configurations réservées admissibles ; la troisième configuration est non estimable selon les critères gelés.

## Données, axe et indépendance
Le jeu primaire de Cox & Vantassel (2018), *Dynamic Characterization of Wellington, New Zealand* ([DOI 10.17603/DS24M6J](https://doi.org/10.17603/DS24M6J)), accompagne le travail méthodologique de [Vantassel & Cox (2022)](https://doi.org/10.1007/s10950-021-10035-y). Les 30 fichiers d'exemple bruts SEG2 ont été obtenus depuis le [dépôt des auteurs](https://github.com/jpvantassel/swprocess/tree/8909a93dd21c59b2b1c39ac66fb9e2799f38e621), commit épinglé, et les 30 empreintes Git blob et tailles vérifiées. Chaque tir : 24 géophones verticaux en ligne, espacement 2 m, 1 500 points par trace à cadence 1 ms et délai −0,5 s. Total 720 traces et 1 080 000 échantillons, mais seulement 30 tirs, nichés dans six configurations du **même site**, pas 720 ou 1 080 000 observations indépendantes. Une seule géométrie terrestre tridimensionnelle est déclarée, une seule ligne mesurée ; la direction/offset du marteau varie. Aucun ensemble de données individuels ou brut tiers n'est republié. Détails de source, licence et limites dans SOURCES.md.

Le nombre d'onde k en rad/m est extrait de la **phase spatiale mesurée simultanément** aux 24 capteurs, à chacune des 12 fréquences fixes de 8 à 30 Hz, en recherchant le maximum de cohérence sur une grille sous Nyquist. Aucune loi de dispersion n'est utilisée pour calculer k. La fréquence f en Hz est la fréquence de la décomposition temporelle ; elle n'est pas une seconde réponse inventée à partir de la loi physique. Il s'agit d'un test de forme de dispersion spatiale à des fréquences déclarées, pas d'une prédiction aveugle du futur ni d'une certification du mode Rayleigh fondamental. L'hétérogénéité du sol peut modifier la dispersion ; la vitesse constante (p=2) est un comparateur simple de milieu homogène, pas une prétention que le terrain est homogène.

Le modèle de comparaison est ω²=A k^p : log(k/1 rad m⁻¹)=a+(2/p) log(f/1 Hz). Le changement de base ω=2πf ne modifie que l'intercept. Les références 1, 2, 3, 4, 5 et 8 (une constante d'échelle ajustable chacune) et la puissance libre ou régression quadratique (intercept/slope libres) sont testées. **L'exposant p n'est pas la dimension D**, en particulier p=4 ne signifie pas D=4. Cette expérience ne mesure aucun flot RG de couplage u. Avec un seul D externe et aucune mesure indépendante de u, la dimension critique d_c est non identifiable et n'est pas calibrée; on n'injecte pas 4. Il s'agit d'une falsification physique observationnelle limitée de la prétention qu'une puissance 4 serait universellement la bonne description d'un changement d'échelle.

## Gel et réserve
- DEV : 15 tirs, trois positions −5,−10,−20 m. Chaque configuration apporte le même poids au modèle; chaque tir qualifié a poids égal dans la configuration et chaque fréquence qualifiée poids égal dans son tir.
- Réserve jamais calculée avant le gel : 15 autres tirs, côtés inversés x=51,56,66 m, cinq tirs par configuration. Le dernier offset est pré-identifié comme bruité dans la fiche de terrain des auteurs; il ne peut être exclu du rapport.
- Le ZIP PREHELD (49 692 octets, SHA-256 `bc1f0d45b9839946d3f0272189314ef2365858e2104ea15c9e58d7ffc36f1639`) contenait protocole, source, code, ajustement et résultats du développement. Il a été relu intégralement à l'identique dans la sauvegarde privée avant le GO. Source, code de calcul, seuils, ajustements et critères HELD n'ont subi aucun changement après DEV.
- Toutes les mesures rejetées restent visibles : SNR spectral médian ≥2, cohérence ≥.6, k hors frontières et exclusion de pic quasi-équivalent. Un tir doit avoir ≥4 fréquences qualifiées, une configuration ≥3 tirs sur 5, puis les trois configurations doivent être admissibles pour le score global et le critère descriptif final. Aucun réajustement ni réparation des mesures.

## Résultats

| Configuration | Tirs admissibles | Fréquences qualifiées (tirs admissibles) |
|---|---:|---:|
| DEV -5 m | 5/5 | 40 |
| DEV -10 m | 5/5 | 41 |
| DEV -20 m | 5/5 | 35 |
| HELD (5 m après extrémité) x=51 m | 5/5 | 37 |
| HELD (10 m) x=56 m | 5/5 | 33 |
| HELD (20 m, source déclaré bruitée) x=66 m | **1/5** | 4 |

DEV : 15/15 tirs, 116/180 fréquences qualifiées. HELD : 11/15 tirs, 79/180 fréquences individuellement qualifiées (74 qualifiées dans tirs admissibles), deux configurations sur trois. Le nombre de motifs de rejet HELD (non exclusifs) est 97 SNR, 42 cohérence, 13 pic ambigu et 12 frontière. **Aucune fréquence basse 8–14 Hz sur la réserve n'est qualifiée**; 32 points des tirs admissibles de 16–22 Hz, 42 de 24–30 Hz. Il faut donc s'abstenir dans la partie basse du spectre; aucune généralisation micro/méso/macro forcée. L'axe fréquentiel n'est pas un horizon temporel : aucune des neuf orientations court/long terme n'est testée ici.

Erreur MAE de log(k), plus petit = meilleur; moyenne de pertes par tir puis par configuration (pas moyenne inter-estimateurs) :

| Modèle | DEV équilibrée | HELD x=51 | HELD x=56 | HELD x=66 | HELD globale |
|---|---:|---:|---:|---:|---:|
| p=1 | 0,162747 | 0,145966 | 0,157641 | NE | NE |
| p=2 | 0,022048 | 0,024302 | 0,022117 | NE | NE |
| p=3 | 0,083216 | 0,074140 | 0,071169 | NE | NE |
| p=4 | 0,113927 | 0,100905 | 0,099178 | NE | NE |
| p=5 | 0,132354 | 0,117088 | 0,116054 | NE | NE |
| p=8 | 0,159995 | 0,141394 | 0,141368 | NE | NE |
| p libre = 1,802979 (DEV) | 0,010464 | 0,018549 | 0,016217 | NE | NE |
| quadratique | 0,010441 | 0,018761 | 0,016291 | NE | NE |

Dans les **deux configurations admissibles seulement**, puissance libre gelée réduit l'erreur contre p=4 de 81,6 et 83,6 %, et contre p=2 de 23,7 et 26,7 %. Le simple p=2 réduit déjà p=4 de 75,9 et 77,7 %. Aucune méthode ne franchit le critère descriptif global à trois configurations. Pas de score équilibré global imputé sur le sous-ensemble favorable; même une réussite locale ne généraliserait pas au-delà de ce site. Avec seulement trois configurations de réserve sur un même terrain, pas d'IC population robuste ni de test significatif de la théorie. L'intervalle fréquentiel qualifié demeure celui déjà rencontré en DEV et ne constitue pas une extrapolation indépendante d'échelle.

Le graphique [dispersion_held.png](dispersion_held.png) conserve les points non qualifiés en gris, les modèles gelés et les trois configurations. Les points isolés qualifiés du troisième panneau n'en font pas un groupe admissible.

## Reproductibilité et audit indépendant
3/3 tests logiciels de base. Recalcul indépendant de la phase de 360 cellules via cosinus/sinus et Tukey analytique, lecture SEG2 par méthode alternative, paramètres DEV et prédictions/erreurs/agrégats HELD : **7 110 assertions réussies**, écart absolu maximum de phase/recalcul 3,52×10⁻¹³. L'audit R0 et le correctif indépendant R1 (avant HELD) sont conservés avec leur diff : correction exclusivement de la représentation flottante nominale de la grille pour reproduire exactement la règle de frontière du pic concurrent. Les calculs scientifiques et fit n'ont pas changé ; voir AUDIT_R1.md. **7/7** JSON DEV et HELD des rejeux identiques à l'octet près. La figure repose uniquement sur les valeurs observées/predites du fichier et est séparée du calcul. Le manifeste global vérifie l'ensemble des livrables; les fichiers bruts nécessaires sont récupérables par les liens/Git blob sources.

Commandes de reproduction dans une nouvelle copie, sans écraser les sorties :
```sh
sha256sum -c FIT_FROZEN.sha256
sha256sum -c AUDIT_R1.sha256
export OPENBLAS_NUM_THREADS=1
python run.py selftest
python run.py dev --out dev_replay_new --raw raw_dev
python run.py held --out held_replay_new --raw raw_held --fit dev_replay_new/fit.json --permit REMOTE_PREHELD_EXACT_READBACK_GO
python audit_r1.py
MPLCONFIGDIR=/tmp/tlog_s82c_mpl python plot.py
```
Le jeton indiqué est pour un rejeu de réserves désormais ouvertes, pas pour réajuster les critères. Python/NumPy/SciPy et matplotlib (figure), versions environment.json. Le script d'audit lit dev/ et held/ et écrit audit.json; script de figure écrit le PNG; exécuter dans une **copie** afin de conserver le manifeste.

## Conclusion
Une calibration automatique de D qui utiliserait cette dispersion comme proxy non justifié de dimension fractale/spatiale serait circulaire ou ambiguë. Ici (D=3) est déclaré, (p\simeq1,803) est la puissance descriptive locale et (d_c) n'est pas mesurée. Nous avons surtout montré sur un vrai instrument pourquoi la forme mesurée peut dépendre du mécanisme, de l'échelle et du support qualifié (C7/C8), et pourquoi la référence 4 ne doit pas être imposée sans contrat. La nouvelle formule de flot doit être testée sur des systèmes et dimensions externes multiples avec couplage u indépendamment mesuré; ce banc ne fournit pas ce matériau. La source aquatique initiale était documentée mais téléchargement des mesures bloqué (HTTP 403) ; ce détour et les sources écartées sont conservés dans SOURCES.md. Le monolithe V3.2.7 et la théorie restent intacts.
