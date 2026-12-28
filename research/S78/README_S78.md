# S78 — Conception expérimentale active : choix de l'excitation, de la mesure et de la calibration

**28 décembre 2026 — campagne de recherche, pas nouvelle version du monolithe.** Outil actif V3.2.5 gelé, SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`. Les deux textes historiques et H8 C1–C8 candidate n'ont pas changé. Référence 4 reste une hypothèse. Les conclusions sont propres aux constructions et mesures ci-dessous.

## Question scientifique et critères

Quand une observation est insuffisante, le choix conjoint de perturbation et capteur apporte-t-il de l'information de façon mesurable, à coût constant ? Comparer répétition, changement d'excitation, changement de capteur, combinaison, et méthodes classiques. Vérifier séparation entre dynamique, support naturel, instrument et information. Les 29 champs sont conservés séparément, avec les familles disponibles, les masques et catégories. Aucun moyennage pour construire une dimension. Les seuils d'adoption et les séparations DEV/HELD sont spécifiques aux bancs; les échecs sont conservés.

L'étude [CAMELOT, tableau 13](https://www.mdpi.com/2306-5729/10/4/45#table_body_display_data-10-00045-t013) illustre une raison physique de tester les excitations : le second mode de flexion Y de B10B11 est identifiable à 11,82–11,88 Hz dans quatre impacts Y rapportés, absent dans quatre impacts X rapportés. Cette observation déjà publiée n'est ni une réserve aveugle S78, ni une preuve de chaos. Les données CAMELOT ne sont pas traitées dans S78.

## Résultats

| Banc | Périmètre | Résultat qualifié |
|---|---|---|
| [A : structure physique](A_physical/README_S78_A.md) | 1 structure, 6 configurations, 72 impacts / 216 traces capteur, 4 DEV + 2 HELD | Le changement de capteur seul domine les autres portefeuilles au support principal. Gain local +29 sur deux configurations, non transféré aux autres fenêtres. Faisabilité, aucune adoption. |
| [B : politiques actives](B_adaptive/README_S78_B.md) | 96 REF, 96 DEV, 72 CAL, 144 HELD indépendants avec alias apparié | 2/5 critères. Acquisition conjointe vs répétition et +29 vs acquisition conjointe simple positifs; comparaisons contre classique/factoriel non confirmées. |
| [C : modèle exact](C_exact/README_S78_C.md) | Énumération rationnelle, deux ou trois lectures | 5/5 contrôles structurels, gain construit dépendant de la qualité de calibration. Aucun test d'efficacité de TLog. |
| [D : dimension et réponse](D_fractal/README_S78_D.md) | 28 DEV + 40 HELD paires indépendantes, 240 batteries HELD + 40 REF et 40 témoins nuls HELD | 1/9 (identité structurelle par construction); aucune des six portes de performance. Référence 4 non confirmée. |
| [V : audit indépendant](V_review/README_S78_V.md) | 393 089 vérifications logiques/scalaires (pas de sujets indépendants); recalcul des formules et des prédictions archivées, portée documentée par banc | Vérifications séparées de la signification physique. |

### A. Données expérimentales réelles : acquisition rétrospective, pas pilotage physique

Source indépendante de Suwała et Jankowski, [benchmark SMART'11](https://info.ippt.gov.pl/~ljank/index.php?id=benchmark.html), six configurations de masse sur la même structure, quatre positions d'impact, trois capteurs, trois répétitions. Accélération et force mesurées; déplacement dérivé exclu. La cible est ici une classification personnalisée une/deux masses ajoutées renseignées par les métadonnées, non la tâche originelle d'identification de masse. Les temps et forces des réponses associées à un impact correspondent exactement; les 216 traces ne sont que 72 événements physiques. Deux événements différents composent chaque portefeuille, 432 portefeuilles recouvrants par configuration et plan, pas 432 réplicats indépendants.

Au support principal 4 096 points (~62,5 ms), Brier conventionnel : répétition 0,199698, excitation seule 0,198855, capteur seul 0,172403, combinaison 0,179046. Avec les 29 champs : 0,169186 / 0,153493 / 0,141737 / 0,147505. Le meilleur plan reste capteur seul; amélioration 17,79 % sur ce plan. À 2 048 ou 8 192 points ce gain ne se reproduit pas (0,169902→0,245281; 0,190659→0,196116). SpectralR2 seul, sur la combinaison principale, atteint 0,133092, mieux que +29 (résultat exploratoire parmi les ablations). Pas de conclusion de supériorité générale, seulement deux configurations réservées, une seule structure. C7 enveloppes descriptives, non contrôle universel de taux d'erreur.

Le refus R0 sur les arrondis d'horodatage du texte source a été conservé. R0a ajuste la tolérance numérique en développement (6 ns à 8 ns, erreur observée 6,015625 ns), précise la qualification Levina–Bickel et le comptage d'audit vide, **avant** réserve et fit. Les six archives originales ont des empreintes et URL documentées mais aucun fichier de signal brut ni PDF tiers n'est redistribué, licence de redistribution non établie. Aucun contact externe.

### B. Sélection active de couples excitation-capteur à budget égal

Systèmes linéaires discrets 2×2. Vérité physique de simulation : rayon spectral supérieur ou inférieur à 1, pas chaos. Chaque stratégie utilise quatre impulsions unitaires, 384 lectures scalaires, même premier couple, et seulement historique acquis. Trois familles réservées nouvelles, trois familles avec paramètres de transfert. 2/5 critères primaires :

- Répétition → conjointe : Brier 0,157379 → 0,082538; gain 0,074841, IC apparié [0,038192 ; 0,108919], Holm 0,0005.
- Conjointe → mêmes acquisitions +29 : 0,082538 → 0,021165; gain 0,061373, IC [0,022166 ; 0,104011], Holm 0,006; erreurs 12 → 4 sur 144. Ce gain concerne la représentation de mesures déjà acquises, pas l'information nouvelle produite par le capteur.
- Conjointe vs factoriel fixe : gain 0,009323, IC traverse zéro; vs classique 0,000755; transfert OOD vs factoriel 0,024994 mais IC traverse zéro et Holm 0,2478. Aucune supériorité générale.
- 143/144 épisodes propres JOINT font les quatre actions. Le changement peut être surtout l'ordre, pas un nouveau jeu de mesures. À 50 % couverture, C8 rang déclaré ne permet pas de qualifier une erreur de calibration : sous alias, le rang déclaré vaut 4 pour 144/144, réel 2, +29 Brier se dégrade de 0,021165 à 0,16193. Seule cette construction définit la vérité du rang.
- L'audit indépendant trouve 17 quasi-égalités d'utilité (écart maximal 2,40e−11, décision originale conforme à son score), 444 très petites utilités négatives dues à l'arrondi de la probabilité, sensibilité près des saturations. Ne pas prétendre une identité des choix entre implémentations flottantes; aucune correction prospective appliquée au fit ni aux résultats figés.

L'audit local R0 et R1 a également échoué à des comparaisons strictes; R2 documente des tolérances de comparaison indépendantes, après résultat, et recalcule les décisions archivées sans modification. Les logs d'échec et les scripts sont conservés.

Le complément de représentation commune insensible à l'ordre est gelé séparément avant HELD, sans nouvelle porte d'adoption. Son R0 échoue à une assertion de renversement à cause de l'arithmétique flottante. R1 est une correction de calcul descriptive, même fit, données et histoire, après ouverture; voir le diff, le log R0 et les sorties séparées, sans prétendre une validation indépendante supplémentaire. Il confirme sur la sous-population 138 groupes de plans factoriels communs que les Brier à 4 mesures sont proches, 0,07398–0,07417. Les gains à 2 mesures demeurent locaux. 29 champs + méthodes classiques/factoriel commun enrichi n'ont pas été soumis au même critère, et ne doivent pas être déclarés inférieurs.

### C. Contre-exemple analytique exact

Un contexte latent détermine quel couple excitation-capteur délivre un signal utile. Deux lectures (indice de contexte puis réponse): choix conjointe bien calibrée 9,5 % d'erreurs, optimum fixe/une seule composante 27,5 %, même politique sous calibration inversée 45,5 %. Les distributions marginales des observations non étiquetées sont exactement identiques sous les trois niveaux de calibration. Un contrôle indépendant de contexte connu (troisième lecture) réduit l'erreur à 13,1 % contre 27,5 % pour répéter un indice sur le contexte inconnu. La calibration indépendante a son propre coût et n'est pas infaillible. C7 égalité des lois observables; C8 transfert de calibration non identifié sans référence. Ce modèle est construit pour établir une possibilité et une limite mathématiques, pas pour généraliser à des expériences physiques.

### D. Géométrie fractale et réponse dynamique

Les noyaux de renouvellement de chiffres de Cantor préservent une même loi géométrique stationnaire mais ont des réponses de relaxation différentes, connues analytiquement. À horizon 192, la réponse moyenne des mécanismes rapide/lent est 0,000361 / 0,375646, 40/40 paires ordonnées dans les trois horizons. Les 732 modèles gelés étudient les 29 champs, les familles typées, ajouts/retraits, et échelles, sans fusion des dimensions. +29 aggrave MSE 0,022915 → 0,024471; H8 C2 rugosité brute 0,021611 descriptif. Les six portes de performance échouent, y compris d/référence/log(n) face aux alternatives. Pour D=4, aucun des huit témoins ne tombe à ±0,25 de 4, ni TwoNN ni Levina–Bickel. À mêmes 256 observations, changer m de 6 à 3 inverse le signe de d−4 dans 28/80 TwoNN et 51/80 LB; changer cadence/n à durée proche inverse 26/80 et 38/80. Sur ces modèles stochastiques, MaxLyapunov brut positif 67/80 à fenêtre 128 et 75/80 à 256. Aucun chaos déterministe n'en découle.

Le nul C7 nommé est une enveloppe empirique de 40 références hétérogènes; 4/40 témoins nuls le dépassent (10 %, borne supérieure Wilson 23,1 %), donc G9 échoue. Ni échangeabilité universelle ni rejet physique automatique. C8 identifie le périmètre de la mesure, pas le système par seul rang. Le contrôle G8 passe parce que le même nuage est copié **par construction**; il ne s'agit pas d'une performance de classification.

## Traçabilité et règle de décision

Les checkpoints A, B principal et sensibilité B, D (protocoles, code, coefficients et normalisations effectives) ont été regroupés **avant** réserve. Archive 594136 octets `2257aa71ff01a40624763a498a7a28ee27079b879f3ab114582f3ac2d83ece88`, relecture distante exacte de 792184 caractères base64 au commit privé `5fd50894de6a1d78652771bf5ca5972cdbec1f9d`. La réserve n'a pas été utilisée pour réentraîner. Les résultats, échecs, amendements explicitement datés et rejeux sont dans les [archives séparées](ASSETS.md). Pas de dépôt lourd à cloner; les ZIP sont des preuves distinctes de l'outil. Le banc A exige les sources d'origine pour un rejeu brut, sans données individuelles ni fichiers tiers redistribués.

**Conclusion S78 :** résultat local substantiel pour les 29 champs sur B, cohérent avec une piste limitée sur A; la calibration et l'observabilité sont déterminantes. Pas d'adoption de H8 comme taxonomie physique, pas de nouvelle loi, pas de nouvelle référence. Conserver le monolithe intact. Pour une confirmation de B, préenregistrer les mêmes enrichissements sur un plan factoriel et des modèles physiques indépendants, et tester de nouveaux mécanismes non linéaires ainsi qu'une référence expérimentale à coût comparable. La décision opérationnelle ne se fonde pas sur une classe ou une moyenne de dimensions.
