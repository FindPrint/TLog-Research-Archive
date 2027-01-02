# S122-A — C9 : une information rare et résolue peut avoir un IQR exactement nul

**Banc synthétique.** Il étudie un défaut de représentation identifié en S121 : une caractéristique numériquement informative mais rare peut être écartée par une garde robuste fondée exclusivement sur l'IQR. Nous distinguons information rare résolue, constante exacte, variation sous la résolution et support manquant. Le moteur V3.6.1 reste intact ; le changement étudié concerne le traitement statistique **externe**, non le monolithe ou les 29 estimateurs eux-mêmes.

## Contrat et métrique

48 groupes indépendants, 24 DEV/24 HELD, 8 réalisations dans chaque groupe. Le taux d'états rares est 1/8 en DEV et 2/8 en HELD. Les 24 groupes HELD comprennent 6 groupes dans chacun de quatre contextes : nominal, support manquant, quantification trop grossière, biais instrumental caché. Le label est assigné avant la mesure et le placement est randomisé dans chaque groupe. Les métadonnées de mesure connues seules sont autorisées dans le modèle, jamais le contexte caché ou l'étiquette. 384 trajectoires couplées à une mesure q instrumentale à deux niveaux effectivement déclarés. Deux flux temporels X et Y de 96 points, 768 batteries F3 V3.6.1, 22 272 champs demandés. Chaque flux conserve ses valeurs individuelles. Les familles C2,C3,C5,C6, 15 sous-ensembles et 29 ajouts individuels, valeurs signées entre mêmes champs X/Y, sont évalués ; le choix de famille est effectué uniquement sur CAL distinct dans DEV. C1 amplitude/confinement et C4 dynamique simple au BASE ; C7 nuls et nuisances, C8 observabilité, C9 calibration, C10 acquisition indépendante (non inventée). Les identités F3 historiques Hurst/DFA et spectral brut/beta passent exactement 768/768, SpectralDimension qualifiée=brut 8/8 (760 indisponibles). Aucune moyenne inter-ancres, aucun test TLog de référence 4 physique.

Mesure q rare : 0 ou 1, résolution δ=.01. La constante c=2 ne contient aucune variation ; t=.001×état varie mais **reste inférieure à la résolution déclarée .01**. Dans DEV l'IQR des trois mesures est exactement zéro. Les deux niveaux de q sont toutefois résolus et représentés chacun dans 24 groupes DEV indépendants ; il est donc possible de conserver q sur son support instrumental **déjà déclaré** sans inventer une information plus fine. L'admission exige au moins huit groupes DEV observés de chaque niveau. La variante C9_Q utilise l'étendue de support déclarée comme échelle si la mesure est qualifiée; C9_CATEGORY encode les niveaux *préexistants* de l'appareil, pas des catégories inventées a posteriori. Exact zéro, constante, sous-résolution, support absent et refus ne sont pas synonymes. Une valeur non qualifiée n'est pas interprétée comme zéro ; une imputation dans le design est explicitement distincte du masque d'absence, et n'est pas une nouvelle mesure.

Les transformations affines déclarées sont vérifiées : 288 corrections et interventions de changement d'unité reproduisent exactement le niveau canonique attendu, 384 tests à offset 2^60 refusent une précision float64 perdue, 48 défauts de résolution et 48 mesures manquantes sont refusés. Le complément de bruit préfixé vérifie 54 perturbations ±.25δ dans le support (niveau conservé) et 36 perturbations ±.75δ hors de δ/2 (refus), aux trois gains et offsets. Ce complément ne qualifie pas un capteur physique réel.

## Résultats prédictifs réservés

Brier, plus petit est meilleur. OLD_Q garde IQR-zero et supprime q, t, c. Il reproduit exactement BASE dans les deux modèles. Les portes et comparaisons préfixées sont évaluées sur groupes HELD séparés. Le tableau complet de chaque combinaison et des champs est dans result.json.

| Méthode | LR, tous HELD | ET, tous HELD | LR, nominal | ET, nominal |
|---|---:|---:|---:|---:|
| BASE = OLD_Q | .1653 | .1791 | .1002 | .0822 |
| C9_Q | .1877 | .3750 | .0736 | .0000 |
| C9_CATEGORY | .1866 | .3594 | .0559 | .0000 |
| BASE+29 = OLD_Q+29 | .1802 | .1710 | .1190 | .0884 |
| C9_Q+29 | .1972 | .3750 | .0985 | .0000 |
| C9 signé | .1999 | .3750 | .1041 | .0000 |
| ET canonique non standardisé | — | .3750 | — | .0000 |
| ET brut non recalibré | — | .1801 | — | .0806 |

Les deux portes nominales passent conjointement, avec six groupes seulement, sous IC simultanés préfixés :

- OLD_Q→C9_Q, nominal : gain LR .02659, intervalle [.01843,.03696] ; ET .08218, [.03103,.13741].
- OLD_Q→C9_CATEGORY, nominal : gain LR .04429, [.02951,.06114] ; ET .08218, [.03103,.13741].
- C9_Q→C9_Q+29, tous HELD : LR −.00957, [−.02282,.00798] ; ET 0, [0,0], **porte refusée**.

Les six comparaisons utilisent des rééchantillonnages de groupes entiers appariés (2 000 rééchantillonnages, Bonferroni 0,05/6, intervalle 99,1667 % par comparaison). Le nominal de six groupes reste fragile malgré cette garde. C9_Q et C9_CATEGORY décrivent **le même capteur**, pas deux informations complémentaires indépendantes ; LR peut réagir à la représentation et à la pénalisation même lorsque le contenu mathématique est identique. La conservation de q par l'arbre non standardisé canonique est aussi efficace sur nominal, ce qui prouve que le gain ne nécessite pas une nouvelle formule d'échelle. L'arbre brut non recalibré ne retrouve pas le même gain.

## Limite décisive : le support et la vérité ne sont pas synonymes

| Contexte HELD | Règle directe couverte | Correct | Faux positifs |
|---|---:|---:|---:|
| Nominal | 48/48 | 48 | 0 |
| Support manquant | 0/48 | 0 | 0 |
| Quantification insuffisante | 0/48 | 0 | 0 |
| Biais instrumental caché | 48/48 | 0 | 36 |

La mesure rare reste métrologiquement résolue sous le biais caché, mais son sens physique est inversé. La règle directe échoue sur 48/48, et le Brier ET atteint 1,0. La résolution et les niveaux instrumentaux déclarés ne qualifient donc pas la fiabilité du modèle de mesure physique (C8/C9). Même en l'absence de biais, un modèle entraîné seulement sur les cas nominaux ignore comment interpréter un masque d'absence qui n'a jamais varié en DEV : ET C9_Q donne Brier .25 dans les contextes manquant/quantifié, alors que la règle directe s'abstient. Ces modèles complets sont des comparateurs, pas une règle déployable qui transformerait une imputation en verdict. Un moteur opérationnel devrait conserver le refus, éventuellement activer un comparateur de secours préqualifié ou acquérir une information indépendante C10; cette politique n'est pas adoptée sur les résultats réservés ici.

Les 15 familles et 29 ajouts individuels sont conservés exhaustivement avec les scores HELD pour l'audit ; seul CAL a choisi la variante (ET famille C2, LR ajout MultifractalDeltaAlpha). Aucune sélection sur HELD. Le contraste signé n'améliore pas le comparateur C9_Q sur tous HELD.

## Reproduction et portée

Graine et protocole fixés avant les valeurs. Le script prend le monolithe V3.6.1 gelé et le helper S116-D (empreintes dans le JSON) :

```sh
python run.py --core TLog_V3_6_1_Universel_Candidate.py --s116-code /chemin/S116/D/run.py --output replay.json --private-output derived.json --raw-output raw.npz
python audit.py --result replay.json --derived derived.json --raw raw.npz --core TLog_V3_6_1_Universel_Candidate.py --output audit_replay.json
python noise_witness.py --output noise_replay.json
```

Ce banc démontre conditionnellement qu'une garde IQR=0 ne suffit pas à déclarer une mesure sans information. Il ne justifie pas de conserver automatiquement toute caractéristique rare, d'utiliser un epsilon, de normaliser à outrance des mesures sous résolution, ni de qualifier un support sans provenance indépendante. La complémentarité C9/C10 requiert une métrologie et un étalon fiables. Aucun changement de V3.6.1, aucune affirmation clinique ou validation physique universelle.

Audit indépendant du calcul : 384 vérifications de statut, 384 distinctions constante/sous-résolution, 48 groupes/splits/prévalences, 768 SD des signaux bruts, 290 champs F3 recalculés directement, 106 scores de modèles et 424 scores conditionnels Brier, six contrastes bootstrap et quatre bilans de règles d'abstention. Les deux exécutions intégrales donnent exactement les mêmes octets de résultat, dérivés et NPZ brut ; deux audits et deux témoins de bruit reproduits à l'octet près.
