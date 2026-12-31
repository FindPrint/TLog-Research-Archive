# S32-B — Générateur borné et contradictions du pipeline intégral

## Verdict
Étude **exploratoire** indépendante (graines 320100–320119), non une validation universelle. Le moteur V2.5.4 est inchangé. Aucune proposition de correction du coeur statistique. Les cinq échecs S30 restent des échecs; aucun cas S31 ni S30 remplacé. Les quatre mondes P/I représentent intervention physique sur la force et instrument altéré: **ils ne sont pas les quatre classes de la théorie**. La convergence d'intégration ne prouve pas un attracteur étrange ni une transition de régime.

### 1. Générateur et convergence
ODE S31-C modifiée explicitement: x'=v, v'=a, a'=-0,7a-v-0,5x+clip(1,5x-x³,-2,2)+A sin(1,2t+phi). A=0,35 avant t=60 et demeure 0,35 sans intervention P; passe à 0,65 pour P=1 après t=60. La partie linéaire est asymptotiquement stable (preuve S31-C), entrée bornée en valeur absolue à 2,65. Intégration séparée sur [0,60] puis [60,80] et qualification après burn 40. Chaque groupe est apparié aux quatre mondes, sans rééchantillonnage de graines. Deux solveurs (RK45 et DOP853), plus Radau sur le premier groupe développement de chaque mécanisme, mêmes paramètres initiaux.
- 20/20 groupes qualifiés, 84/84 intégrations réussies.
- Écart absolu standardisé maximal sur x,v,a entre solutions et DOP853 : 0.000155435, seuil préfixé 0,01.
- Norme maximale sur les pas acceptés: 19.426848, borne Lyapunov minimale calculée 239.794777. Aucune singularité déduite.
- 1601 sorties régulières à 0,025 unité après burn par trajectoire, 3 fenêtres nominales x128 à pas 0,075 avant/autour/après 60. Elles ne sont pas des unités indépendantes.

### 2. Mesures et contrat
x altéré par I selon famille: gain 1,5 et offset, supplément de bruit, horloge décalée de 0,15 après seuil, projection de x vers v. v et a sont témoins de la même dynamique et non trois systèmes indépendants. Bruits de lecture appariés, observations identiques avant intervention vérifiées. Horodatages effectivement utilisés conservés dans data.npz; les axes avec x désaligné ne démontrent pas une relation simultanée. F1/F2 et axes sont des loupes descriptives, non des étiquettes de vérité. 
Plan gelé: 8 groupes dev, 4 calibration indépendante, 8 réserve (32 mondes). Aucun réajustement post-réserve. Comparaisons de prédiction à budget **512 lectures scalaires**, deux des trois flux et périodes avant+après; autour chevauche les fenêtres et ne sert pas au score. Les alternatives hors ligne observées sur le troisième capteur ne sont pas des lectures gratuites d'une politique déployée. Le garde leave-one-mode-out utilise exactement les mêmes lectures et ne reçoit ni mode réel ni vérité.

### 3. Inventaire natif et loupe
- 720 références temporelles, 380 batteries uniques avec 11020 emplacements (29 champs, 28 numériques et un SpectralRegime catégoriel archivé).
- 10277 retraits numériques réellement évaluables; 6080 masques de classes recalculant les ancres; 1520/1520 tests de bruit évaluables.
- Ancres disponibles C1/C2/C3/C4 = [380, 380, 380, 31]; une ancre C4 disponible ne vaut pas PASS de sa porte native. Absences conservées dans toutes les matrices.
- 1440 références orientées contrôle→cible (toutes paires des trois flux dans les deux sens), 920 calculs uniques; 80 références horodatées non concordantes, drapeau explicite. Ne pas attribuer l'axe à un effet causal.
- F1: 380 résultats (363 par cache strictement équivalent, autres directs); distribution native {'saturation': 380}. Aucun verdict physique.
- F2 réduit B_boot=B_iaaft=B_perm=3, sans stress, sur le premier groupe de réserve par mécanisme, x dans les quatre mondes/trois fenêtres: 48 références, 36 calculs uniques, résultat ref hypothétique {'indéterminé': 34, 'pas de plateau': 2}. Statuts porte C4 {'NON_APPLICABLE_NON_POWERLAW': 27, 'PASS': 6, 'DEGRADED': 3}. F2 réduit **pas une validation complète** au budget par défaut. Une F2 complète additionnelle n'est pas revendiquée.
- 4378/4896 différences signées estimateur−ancre descriptives dimensionnelles approximatives en réserve, par classe et régime de fenêtre; les catégories de signes ne sont pas des distances physiques étalonnées. Résidus bruts, disponibilité et médianes par fenêtre/mécanisme archivés.

### 4. Comparaison gelée
Classificateur logistique régularisé (C=.1), imputation médiane et échelle sur dev uniquement, seuil de confiance médian de calibration, sans refit réserve. Score joint P/I, erreurs marginales physiques/instrument distinctes. Modèle simple utilise moyenne, écart type, lag1, énergie basses fréquences et différence RMS/corrélation; le combiné y ajoute ancres, champs numériques et contradictions signées. Les 28 ajouts/retraits et 16 masques de classes en score sont des ablations de caractéristiques; les LOO natifs recalculent effectivement les ancres séparément. C4 ne doit pas être assimilée à un témoin nul toujours valide. 
| Variante | Erreurs jointes | Perte log (nat) | Erreurs P / I | Acceptations | Err. acceptées | Risque | Couverture |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01/simple | 16/32 | 1.1078 | 14 / 4 | 29 | 15 | 51.72 % | 90.62 % |
| 01/anchors | 16/32 | 1.1048 | 13 / 5 | 25 | 13 | 52.00 % | 78.12 % |
| 01/contradictions | 16/32 | 1.1143 | 13 / 5 | 10 | 4 | 40.00 % | 31.25 % |
| 01/raw | 17/32 | 1.3366 | 12 / 9 | 15 | 6 | 40.00 % | 46.88 % |
| 01/combined | 16/32 | 1.4132 | 11 / 7 | 16 | 7 | 43.75 % | 50.00 % |
| 01/simple_guard | 16/32 | 1.1078 | 14 / 4 | 0 | 0 | N/A | 0.00 % |
| 01/combined_guard | 16/32 | 1.4132 | 11 / 7 | 2 | 1 | 50.00 % | 6.25 % |
| 02/simple | 18/32 | 1.1399 | 16 / 4 | 26 | 14 | 53.85 % | 81.25 % |
| 02/combined | 22/32 | 1.7451 | 16 / 11 | 19 | 11 | 57.89 % | 59.38 % |
| 12/simple | 24/32 | 1.4089 | 16 / 16 | 18 | 13 | 72.22 % | 56.25 % |
| 12/combined | 26/32 | 2.0051 | 20 / 16 | 20 | 16 | 80.00 % | 62.50 % |

Gain primaire simple−combiné: +0.00 points, IC bootstrap par groupe dans chaque mécanisme [-0.125, 0.15625], gains par mode {'0': -0.125, '1': 0.125, '2': 0.125, '3': -0.125}. Porte primaire: False, porte risque/couverture: False. À huit groupes de réserve, les intervalles sont fragiles, notamment risque nul; ce ne sont pas des garanties de population. Les modèles leave-one-mode-out sont des protections empiriques de consensus de sous-modèles, pas une garantie que tous modèles d'erreurs pertinents sont contenus dans leur ensemble. 
Témoin exact de remplacement: v/a strictement identiques pour I=0/1 à P fixé (40 paires sur tous groupes, 16 en réserve), y compris horodatages. La suppression de x supprime l'unique observation directement modifiée par I; tout classificateur forcé déterministe utilisant v/a seulement a erreur jointe >=50 % dans ce banc équilibré, indépendamment de TLog. Aucun ajustement ni choix post-hoc du meilleur masque. Toutes les variantes et coefficients, prédictions, probabilités et seuils sont dans results. Pas de déploiement ni passage de classe théorique sur cette seule campagne.

### 5. Reproductibilité
Correction avant données du masque vide SciPy documentée dans AMENDMENT.md; aucun nouveau paramètre. Cache F1 documenté dans CACHE_AMENDMENT.md et code direct conservé; ne modifie pas le monolithe. Protocole et scripts scellés; réexécution:
- python run.py --stage generate --out results_replay 
- python run.py --stage native --out results_replay --workers 2
- python run.py --stage score --out results_replay
- python audit.py --out results_replay
- python replay.py
Le budget F2 est réduit et ses limites sont explicitement maintenues. Le rejeu sélectif contrôle exactement les opérations annoncées, pas toutes les batteries.
## Contrat secondaire de timestamps réellement disponibles
- 01/combined: 28 alignés, 4 désalignés, 13 acceptés dont 4 erronés, couverture 40.62 %, risque 30.77 %.
- 01/simple: 28 alignés, 4 désalignés, 25 acceptés dont 11 erronés, couverture 78.12 %, risque 44.00 %.
- 02/combined: 28 alignés, 4 désalignés, 16 acceptés dont 8 erronés, couverture 50.00 %, risque 50.00 %.
- 02/simple: 28 alignés, 4 désalignés, 23 acceptés dont 11 erronés, couverture 71.88 %, risque 47.83 %.
- 12/combined: 32 alignés, 0 désalignés, 20 acceptés dont 16 erronés, couverture 62.50 %, risque 80.00 %.
- 12/simple: 32 alignés, 0 désalignés, 18 acceptés dont 13 erronés, couverture 56.25 %, risque 72.22 %.
Ce garde ne prend pas la vérité d'intervention ni le mode comme entrée; ses métadonnées sont parfaites par construction. Non transférable automatiquement à une horloge instrumentale réelle.

Rejeu effectivement réalisé: {'F2_panel_replayed': False, 'data_arrays_exact': {'actual_t': True, 'latent': True, 'seeds': True, 'x': True}, 'full_native_replay': False, 'parity_precomputed_independent': True, 'score_and_audit_files_exact': ['scores.json', 'predictions.json', 'models.json', 'audit.json', 'signed_residuals.json'], 'selected_directed_axes_recalculated': 24, 'selected_native_recalculated': 12, 'solver_json_exact': True, 'source_precomputed_independent': True}

Voir le manifeste SHA-256 relatif au dossier et les sources scellées. Moteur SHA-256: 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67.

### Rejeu partiel supplémentaire F2
Le panel primaire de 36 calculs sur 48 références est **entièrement terminé**. Le second passage de F2 en checkpoints a été arrêté après disponibilité de la sortie primaire complète et quatre checkpoints du second passage (4/36), tous exacts. Les 32 autres ne sont pas revendiqués comme rejoués; le booléen F2_panel_replayed=false désigne l'absence d'un rejeu intégral. Voir results/F2_checkpoint_replay_status.json, F2_REPLAY_SCOPE.md et les quatre checkpoints. L'option F2 plein défaut n'a pas été exécutée. 
Rejeu source complet 20 groupes: fichiers data.npz et solvers.json identiques à l'octet, conservés dans replay_stage. Rejeu des 12 batteries/F1 sans cache et 24 axes effectivement réalisé par parity.py; 5 fichiers de score/audit identiques. Les 380 batteries ne constituent pas 380 groupes indépendants. Les 80 références d'axes désalignées restent descriptives.
