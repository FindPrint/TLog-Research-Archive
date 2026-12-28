# S79-C — Calibration externe, référence 4 et réponse dynamique

**Statut : banc contrôlé synthétique, expérience de métrologie et falsification d'une équivalence universelle.** Ni théorie physique validée, ni nouvelle phase, ni modification de V3.2.5. La référence 4 reste exactement celle testée avant réserve.

## Hypothèses, unités et banc

Le choix d'une origine et d'une unité pour une ancre est un problème de mesure. [THEORY_NOTE.md](THEORY_NOTE.md) donne deux identités mathématiques : une reparamétrisation affine à pente positive permet d'aligner arbitrairement les références sans information nouvelle ; pour g>0, T_r=(d-r)g et T_s vérifient T_r=T_s+(s-r)g. Le nombre 4 n'a un sens commun que si un estimand et une unité sont ancrés indépendamment de la référence. Ne jamais forcer des ancres incommensurables dans une moyenne.

Le banc fixe la véritable dimension géométrique d=2,3,4,5,6 par un plongement régulier dans R⁸ dont le rang est d. Ce sont des populations continues, pas des prétendus fractals d'estimation finie. Quatre ancres locales comparables (TwoNN et Levina–Bickel dans les implémentations native et F3) reçoivent chacune leur calibration individuelle d_true=a*d_mesuré+b+c*ln(n/256) ajustée sur DEV. F3 standardise les colonnes et limite le nombre de vecteurs, contrairement au voisinage euclidien natif ; les valeurs et supports restent distincts. Les champs temporels hétérogènes ne sont pas assimilés à cette dimension intrinsèque.

- 60 groupes DEV, 240 vues de nuage emboîtées : boîtes uniformes et nuages normaux, quatre n=64/128/256/512, L/L0∈{2,4,8,16}.
- 80 groupes HELD, 320 vues emboîtées : familles inédites Laplace anisotrope et graphe non linéaire lisse, n=96/192/384/768, L/L0∈{3,6,12,24}. Ainsi quatre tailles distinctes et deux nouveaux supports.
- L/L0 est une longueur physique dans des unités définies de l'espace de mesure, pas la taille d'un réseau thermodynamique ; elle ne représente ni n points ni d coordonnées. Échelle scalaire indépendante de d et μ, et non modification de phase.
- Dans chaque groupe, deux dynamiques contrôlées opposées de même géométrie : dx1/dt=μx1−b*x1^(p+1), dxj/dt=−xj pour j≥2. Stable localement à l'origine pour μ<0, instable pour μ>0. La vérité est le signe du taux propre μ du Jacobien, non le régime dynamique global d'une trajectoire. Le cas μ=0 n'est pas une vérité étiquetée. La saturation non linéaire à amplitude finie diffère selon les familles ; les réponses sont mesurées indépendamment du nuage initial.
- Le pulse initial de 0,25 est suivi sur 192 points entre t=0 et t=8, bruit iid de σ=0,35 dans les unités normalisées. Deux instruments appariés utilisent exactement le même bruit, mais le gain réel du second est nul et reste déclaré à 1. Un étalonnage de 64 lectures indépendantes d'une entrée connue distingue ce cas contrôlé. Les 160 chemins propres/160 chemins alias appartiennent aux mêmes 80 groupes, pas à 320 sujets indépendants.

Calibrations, 252 modèles, paramètres de transformation, candidats à référence 2,4,8 et référence libre choisie sur DEV et cinq formes de g(n) ou g(L), sont gelés avant HELD. Sélection libre par Brier de réajustement DEV, **pas une estimation indépendante de la référence**. Aucun refit HELD.

La base de réponse est riche et reçoit les mêmes 192 mesures que +29 : 12 moyennes et écarts types par bloc scalaire (pas de moyenne entre ancres), pente et lag-1. La version +29 conserve les champs numériques, indicatrices de non-estimabilité et catégorie spectrale des 29 champs. Les batteries 64/128/192 sont enregistrées séparément pour la disponibilité. Les 29 champs ne servent pas à modifier géométrie d ni les étiquettes. Les T sont construits sur chaque estimand externe admissible individuellement et la vérité d, sans moyenne d'ancres.

## Résultats : 5/17 critères, une seule amélioration de performance préétablie

Les tests G1 et G4 sont appariés sur les 80 groupes indépendants HELD, 2 000 bootstraps, 9 999 randomisations de signes, Holm sur huit comparaisons. La marge G1 exige une baisse de MAE d'au moins 0,10, G4 une baisse de Brier ≥0,01. Les autres portes contrôlent qualification, rappel géométrique ou propriétés structurelles.

### A. Calibration géométrique

| Ancre | MAE brute | MAE calibrée | Gain | IC95% apparié du gain | p Holm | G1 | D=4 brut→calibré (±0,25), /64 |
| -- | --: | --: | --: | -- | --: | -- | -- |
| Native TwoNN | .353024 | .307634 | .045390 | [.021378,.069536] | .0024 | NON, marge | 35→41 |
| Native LB | .285914 | .224359 | .061554 | [.033387,.090526] | .0014 | NON, marge | 34→39 |
| F3 TwoNN | .355273 | .323397 | .031876 | [.003537,.062626] | .093 | NON | 30→40 |
| F3 LB | .361528 | .213989 | .147538 | [.091927,.202891] | .0008 | OUI | 25→37 |

Les quatre pentes externes sont positives. Les quatre estimateurs sont disponibles sur 320/320 vues, mais 131–133 sont hors du support d'étalonnage (n, L ou dimension brute). Ces cas restent dans les résultats, étiquetés extrapolation, non automatiquement fiables. F3 LB en support : MAE .381885→.199246 sur 189 vues ; hors support .332158→.235260 sur 131 vues. Ce sont des stratifications descriptives dépendantes des mêmes groupes.

Une vraie amélioration métrologique existe, propre à F3 LB sous ce protocole et ces nouvelles familles. Toutefois aucun des quatre G2 ne parvient à 80% de rappel géométrique à ±0,25 sur les 64 vues d=4. **Simultanément les quatre ancres : seulement 12/64**, donc G3 échoue. Et même une parfaite identification de d=4 ne serait pas une identification du seuil dynamique.

### B. Valeur 4 et logarithme : aucun G4 ne passe

Brier HELD de BASE+d+g(n) et BASE+d+g(n)+T avec g=ln(n)/ln(256), mêmes supports, mêmes modèles logistiques, mêmes variables primitives. Valeur plus petite préférable.

| Ancre | BASE+d+g | +T2 | +T4 | +T8 | +T libre DEV |
| -- | --: | --: | --: | --: | --: |
| Vérité d | .05621008 | .05643664 | .05646382 | .05645402 | .05644091 |
| Native TwoNN | .05557237 | .05571444 | .05572919 | .05571467 | .05570474 |
| Native LB | .05715265 | .05751849 | .05756458 | .05755214 | .05753133 |
| F3 TwoNN | .05513240 | .05514235 | .05514373 | .05514325 | .05514266 |
| F3 LB | .05653747 | .05679939 | .05683148 | .05682091 | .05680581 |

Les quatre gains prédictifs de r=4 (estimands mesurés) sont négatifs (−0,0000113 à −0,0004119), Holm=1. Le choix libre DEV sur le logarithme de n prend la frontière de grille r=9 pour les cinq ancres, non 4. C'est un choix de régularisation/représentation par resubstitution, sans interprétation physique.

À d vrai, pour r=4, g(n) logarithmique, linéaire, racine, saturant, constant donnent respectivement .05646382, .05642357, .05646704, .05644280, .05642136. Sur L/L0 les scores respectifs sont .05614329, .05590751, .05618695, .05615671, .05642136. Aucun signal ne justifie un logarithme unique. La comparaison complète des 50 combinaisons ancres/taille/forme et références est dans held/summary.json ; les comparaisons hors primaires sont descriptives.

Les 9 600 contrôles de paire T égales et 48 000 identités de jauge/bases (écart arithmétique maximal 7,55×10⁻¹⁵) passent G5 et G8, **structurels, non performances**. Même avec la vraie dimension, les deux signes de μ ne peuvent être distingués par n,d,L seuls : erreur minimale 50 %, Brier minimal .25, car les variables sont identiques au sein de la paire. Cette construction réfute l'identification sans hypothèses, pas une relation spécifique de domaine.

### C. Réponse temporelle et 29 champs

Le comparateur BASE, mêmes 192 mesures, Brier .055194 ; +29 .071574, dégradation. Le modèle BASE a 12 erreurs /160 chemins (48/640 lignes répétées sur n) ; +29 13/160 (52/640 lignes). Les 480 batteries propres HELD ne sont pas 480 expériences physiques indépendantes. L'évaluation ne porte pas sur une moyenne inter-ancres.

MaxLyapunov brut est non estimable sur les 160 préfixes 64 ; à 128 et 192 points, les 80 chemins stables localement, tout comme les 80 chemins instables, portent tous un signe positif. Ce sont des pulses bruités, aucun chaos déterministe n'a été déclaré et un signe brut ne mesure pas la stabilité de l'origine. À 192 points SpectralDimension est indisponible 160/160 et SpectralRegime catégoriel 160/160.

L'alias gain nul rend les deux chemins effectivement identiques aux mêmes bruit et n. BASE garde une Brier ~.5 (probabilités saturées par transfert erroné) et 320/640 erreurs, donc 50%. La mesure perd l'information, même si le modèle ou la dimension sont riches. Ne pas assimiler cette erreur de calibration instrumentale à un nouveau régime physique.

### D. C7, C8 : qualification référée au modèle explicitement nommé

C7 teste uniquement le nul « aucune réponse au pulse », moyenne sous bruit iid gaussien de σ connu. Correction Bonferroni sur les préfixes 64/128/192, 200 témoins indépendants réservés : 9/200 rejets, 4,5%, IC Wilson [.02385,.08330], G6 passe. 160/160 réponses propres rejetées ; alias 6/160, soit 3/80 groupes (les deux chemins alias partagent le bruit et sont identiques). Ce n'est pas un contrôle de rejet universel sur toute dynamique ou tout bruit ; le nul, le bruit et son échelle sont connus ici par construction, et le rejet ne prouve ni stabilité, ni chaos, ni causalité.

C8 calibration indépendante : 80/80 groupes propres qualifiés, 0/80 alias qualifiés par gain estimé autour de 1 à ±0,25 sur les 64 lectures d'étalonnage (G7 passe sous ce modèle). Coût d'étalonnage distinct du pulse, nécessité d'une référence connue. Les déclarations de gain seules sont identiques dans les deux cas. Ce contrôle complémentaire n'est pas une preuve qu'un rang déclaré ou un indice de dimension suffit. L'extrapolation du calibrateur géométrique est marquée séparément.

## Intégrité et relecture

- Protocol/source et fit réel gelés avant HELD, archive S79_C_PREHELD.zip SHA256 7f5406439bdf67a350d6036d0508c3d2fd8130f74752f960cbe81385e0c52e5a. Lecture distante privée exacte avant autorisation HELD, documentée par event de readback.
- 252 modèles réellement ajustés sérialisés dans dev/fit.json ; audit DEV sans refit, 756 vérifications d'échelle/masque, gradient objectif max 1,2937×10⁻⁵ et médian 2,2185×10⁻⁶.
- 8 276 vérifications de revue locale indépendante (audit_s79c.py n'importe pas le runner et utilise cdist, formules locales explicites, reconstruction des matrices et probabilités, groupements/portes et Holm, loi analytique du pulse et nul). 321 920 probabilités vérifiées ; écart maximal 2,22×10⁻¹⁶ ; dimension directe 5,33×10⁻¹⁵ entre calculs.
- Rejeux exacts workers2→1 sur 2 fichiers DEV et 6 HELD (dont toutes les prédictions et pertes), voir replay_verification.json. L'audit est identique au rejeu.
- Les nuages synthétiques sont rejouables depuis les graines et leur empreinte à chaque préfixe ; les séries de réponse et les 29 champs individuels, véritable d, L, n, statuts, données de calibration, prédictions, états C7/C8 et scores sont archivés. Aucune donnée individuelle tierce.
- PRE_DEV.sha256 original conserve son chemin relatif de lancement ; PRE_DEV_PORTABLE.sha256 est sa copie avec noms relatifs au ZIP, sans changer les empreintes.

## Rejouer

Placer la version gelée sous monolith.py dans une copie de travail (ou définir TLOG_MONOLITH avec le chemin), SHA256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Lien direct immuable :
https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/e20e1e182c28632ada540baddf0e2bb9239ef974/TLog_V3_2_5_Universel_Candidate.py

    sha256sum -c MANIFEST.sha256
    sha256sum -c PRE_DEV_PORTABLE.sha256
    sha256sum -c FROZEN.sha256
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_dev.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_s79c.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s79c.py dev --output dev_replay --workers 1
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s79c.py held --output held_replay --fit dev/fit.json --workers 1

Utiliser les sorties dans des répertoires séparés ; ne pas écraser la réserve historique. Le manifeste et les 8 rejeux sont exacts sur l'environnement consigné, pas une affirmation d'identité bit-à-bit entre plateformes.

**Verdict :** un gain de calibration externe de F3 LB, aucun gain spécifique de la référence 4 et du logarithme, aucun mécanisme universel validé. Conserver séparés la géométrie, les mesures de dynamique, les conditions d'observabilité et leurs unités. Le monolithe universel et H8 restent gelés.
