# S32-A — Diagnostic de fiabilité des capteurs de NO₂ en conditions réelles

## Source et portée
Nouvelle source, jamais utilisée dans les bancs F25 précédents : Emma Thulliez, Bruno Portier, Michel Bobbia, Jean-Michel Poggi, « Air quality low-cost sensors and monitoring stations NO₂ raw dataset in Rouen (France) », Data in Brief 49 (2023), 109398 ([article](https://pmc.ncbi.nlm.nih.gov/articles/PMC10371778/)). Données v1 Bobbia et Thulliez, [DOI 10.17632/82dnstrd93.1](https://doi.org/10.17632/82dnstrd93.1), licence CC BY 4.0 selon [page éditeur](https://data.mendeley.com/datasets/82dnstrd93/1). Neuf unités AirSensEUR, quatre capteurs de gaz (tensions µV, donc non directement comparables à concentrations) + température, humidité, pression, et deux analyseurs HORIBA APNA 370 par chimiluminescence, co-localisés aux stations QDP/SUD3. Les auteurs documentent le changement de site, les interruptions et la dérive possible. Acquisition originale à des granularités différentes, export par moyennes horaires UTC; aucune certification du support exact intra-heure. Les déplacements ne sont pas un label de régime ni une preuve causale. Les références sont des observations instrumentales distinctes avec leurs propres incertitudes ; plusieurs capteurs au même site/instant partagent la même référence. Source publique 9/9 SHA-256 éditeur vérifiés, fichiers d'origine non dupliqués ici; tranches dérivées, URL et empreintes préservées.

Protocole d'affectation par appareil **et plage temporelle disjoints** gelé avant téléchargement (GEL.sha256). Sept flux ×64 heures =448 valeurs par fenêtre sélectionnée, aucune compaction. Le diagnostic porte sur l'erreur de calibration du **même décodeur linéaire Ridge** face au NO₂ de référence; aucun score théorique ne sert de vérité. Le décodeur est appris sur développement seulement; pour entraîner le diagnostic, les erreurs du développement sont calculées par leave-one-device-out. Modèles de risque Ridge alpha=10, normalisation et imputation (indicateur missing distinct) du développement. Aucune donnée future ni référence réservée n'entre dans l'inférence. La cible est l'erreur de fenêtre et non la concentration prévue par le pipeline TLog; seuil illustratif MAE>10 µg/m³, pas seuil sanitaire ou réglementaire. Il s'agit d'une qualification rétrospective à fenêtre achevée à budget égal, non d'une acquisition réelle pilotée.

## Qualification de la réserve
| Phase | Appareil | Grille | Support valide | Sélection | Réf complète | Lacune/doublon | Non-fini capteur | Site non constant |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| train | ASE4 | 13 | 9 | 8 | 5 | 0 | 4 | 0 |
| train | ASE5 | 13 | 8 | 8 | 4 | 0 | 5 | 0 |
| train | ASE7 | 13 | 5 | 5 | 5 | 1 | 7 | 0 |
| cal | ASE6 | 15 | 13 | 8 | 8 | 0 | 2 | 0 |
| cal | ASE10 | 15 | 12 | 8 | 7 | 0 | 3 | 0 |
| held | ASE8 | 22 | 13 | 8 | 8 | 4 | 5 | 0 |
| held | ASE11 | 22 | 0 | 0 | 0 | 8 | 14 | 0 |
| held | ASE12 | 22 | 17 | 8 | 6 | 0 | 5 | 0 |
| held | ASE13 | 22 | 1 | 1 | 1 | 8 | 13 | 0 |

Le plafonnement à huit fenêtres par appareil est une règle de budget préfixée et indépendante de la référence. Aucun remplissage artificiel ni rejet selon erreur. Les 17 fenêtres de réserve sélectionnées ne représentent que trois appareils (ASE11 inévaluable avec sept flux complets), un seul appareil fournit une seule fenêtre. 15 références complètes sur 17, et les deux fenêtres sans référence complète restent dans la couverture mais jamais comptées comme succès. Les mêmes sites et dates proches créent de la dépendance. Parmi 1 088 lignes horaires de réserve, seulement 1 024 couples station-heure distincts (64 références partagées, deux appareils au plus par couple), indépendamment des références manquantes. Développement : 1 344 lignes/896 station-heures ; calibration 1 024/1 024. Ce décompte est une preuve directe que compter chaque ligne comme sujet indépendant serait erroné. Diagnostic de support secondaire (conçu après qualification et avant lecture des erreurs) : ASE11 possède 14 grilles temporelles exactes, mais aucune fenêtre complète pour aucun canal seul; retirer un canal ne la récupère donc pas. ASE12 gagne une fenêtre brute en retirant séparément NO₂ ou Ox (17→18), ASE8 gagne trois en retirant NO₂ (13→16) mais perd son canal principal. Aucun changement de support de l'expérience, ce calcul n'évalue pas les performances d'un autre budget. Voir out/support_sensitivity.json. Les résultats sont descriptifs; **aucune adoption opérationnelle ni généralisation inter-population**, indépendamment des métriques.

## Résultats gelés sur réserve
La moyenne de l'erreur réelle du décodeur est 23.557 µg/m³ sur références disponibles ; 10/15 fenêtres dépassent le seuil d'erreur illustratif.

| Politique | MAE de la prédiction d'erreur (µg/m³) | Brier pseudo-proba | Acceptées /17 | Mauvaises/acceptées avec ref | Risque | Couverture des 88 cases grille | Risque rang 50% |
|---|---:|---:|---:|---:|---:|---:|---:|
| simple | 14.686 | 0.319 | 14 | 7/12 | 58.3 % | 15.9 % | 28.6 % |
| raw | 14.965 | 0.317 | 14 | 8/13 | 61.5 % | 15.9 % | 71.4 % |
| anchors | 14.596 | 0.313 | 15 | 8/13 | 61.5 % | 17.0 % | 42.9 % |
| contradictions | 219.025 | 0.329 | 9 | 5/8 | 62.5 % | 10.2 % | 57.1 % |
| diagnostics | 14.794 | 0.318 | 15 | 8/13 | 61.5 % | 17.0 % | 42.9 % |
| full | 87.782 | 0.330 | 9 | 5/8 | 62.5 % | 10.2 % | 57.1 % |
| envelope | 87.782 | 0.330 | 7 | 3/6 | 50.0 % | 8.0 % | 57.1 % |

Risque = proportion des erreurs >10 parmi les décisions avec référence disponible; couverture sur les 17 fenêtres sélectionnées, et sur toute grille (88), distinguées. Brier utilise une transformation logistique prédéfinie de l'erreur estimée, et ne prouve pas calibration probabiliste. L'enveloppe est une intersection exploratoire de seuils de scores de trois modèles; aucune garantie mathématique sur ces données. Les seuils sont médianes des scores de calibration (16 fenêtres), même si la référence de l'une de celles-ci est incomplète. Rang 50% descriptif, non une règle gelée.
Gain relatif de full face au simple : -497.7 %; gates : {'coverage_ge30pct': True, 'nonnegative_each_sensor': False, 'relative_gain_ge5pct': False, 'risk_each_device_le10pct': False, 'risk_le10pct': False}. Même si un critère passe, pas de déploiement sur une population d'appareils de cette taille.

| Appareil | Fenêtres/ref | Simple prédiction erreur | Full prédiction erreur | Simple accepte / mauvaises connues | Full accepte / mauvaises connues |
|---|---:|---:|---:|---:|---:|
| ASE12 | 8/6 | 19.098 | 93.969 | 8 / 1/6 | 5 / 1/4 |
| ASE13 | 1/1 | 5.443 | 54.839 | 0 / 0/0 | 1 / 1/1 |
| ASE8 | 8/8 | 12.531 | 87.260 | 6 / 6/6 | 3 / 3/3 |

### Diagnostic d'extrapolation après score, sans retrait ni recalage
- Simple : gamme des erreurs prédites 26,50–88,32 µg/m³; MAE QDP/SUD3 11,74/19,10. Brut29 : 24,00–44,74 ; ancres seules 24,61–72,56 ; contradictions seules 17,63–1032,65, MAE 219,02.
- Full prédit 23,09–394,31 µg/m³. Trois fenêtres dominent 858,44/1316,74 (65,2 %) de la somme des erreurs absolues, ASE12 25/01 (prévision 394,31 contre erreur réelle 9,67), ASE8 25/01 (322,27 contre 16,43), ASE8 15/02 (195,78 contre 27,83). Les deux sites se dégradent: QDP MAE83,66 et SUD3 93,97. Tous les cas restent inclus.
- L'analyse algébrique du modèle gelé montre le rôle d'un contraste de température ASE_T C3−C4 et son inverse C4−C3. Support en apprentissage 5/21, mais **seulement 2/14 fenêtres de référence complète** (valeurs 1,24847 et 1,25442) parmi les lignes d'ajustement. L'imputation médiane des autres valeurs conduit à un écart-type train minuscule : 0,001124. Sur ces trois fenêtres réservées, z-scores du contraste −939,15/−839,87/−626,01; chaque orientation inverse a contribution log identique malgré signe opposé. Contributions conjointes au log-erreur full +2,685/+2,401/+1,787, plus importantes que les autres blocs. Log→exp amplifie la dégradation. Les contrastes sont algébriquement redondants et la faible variance de référence n'est pas une calibration de la dispersion réelle. En calibration 11/16 contrastes disponibles; en réserve 9/17. Ceci établit le mécanisme numérique de ces prédictions (décomposition des termes linéaires), pas une attribution causale aux capteurs ni une propriété de C3/C4. 
- Si les deux références incomplètes correspondent à des erreurs inconnues, les bornes descriptives du risque parmi TOUTES acceptations sont simple [50,0 %,64,3 %], full [55,6 %,66,7 %], enveloppe [42,9 %,57,1 %]. Aucun garde ne respecte le seuil de 10 %.
- Fichier postscore_diagnostic.json, feature_support_postscore.json : diagnostic postérieur transparent, pas nouveau score ou modèle. Ce résultat suggère un futur test indépendant de qualification du support de chaque caractéristique, normalisation avec régularisation des échelles, garde hors support, déduplication des orientations algébriquement redondantes dans la modélisation (tout garder pour la loupe), sans retoucher la réserve actuelle.

## Loupe native et ablations
378 batteries (378 séries aux empreintes distinctes), 29 champs dont SpectralRegime catégoriel; disponibilité ancres [378, 378, 378, 167] (C4 ancre spectrale disponible ≠ porte C4 qualifiée par F2). Diagnostics {'autocorr_lag1': 378, 'sample_en_vs_perm': 363, 'spectral_non_flat': 378, 'time_reversal_asymmetry': 378}, 7263 influences signées leave-one-field-out disponibles (recalcul de la même ancre sans un champ brut), 3270 différences orientées d'ancres calculables. Chaque valeur est une caractéristique descriptive avec unités/échelles hétérogènes, pas une mesure de causalité. Tous les champs non calculables restent nuls dans les exports, imputation des modèles uniquement selon développement et indicateur manquant. Le scan natif de 42 orientations distinctes par fenêtre donne 2268 axes (contrôle i → cible j, puis inverse), sans prétendre à un seuil physique ou à un test de significativité. Le score de sélection reçoit les mêmes 448 lectures pour toutes les variantes. Les ablations des champs bruts ne suppriment pas l'information indirecte portée par les ancres; ablation de flux = retrait/ajout de caractéristiques natives en conservant les flux simples, pas ablation du matériel. 95 politiques dont contrôles et combinaisons, 16 masques, 29 ajouts/retraits de champs et 7 ajouts/retraits de flux; tous résultats dans out/results.json, sans sélection posthoc ou multiplicité interprétée comme preuve.

Panel séparé ASE8 autour de la date publique 4 mars 2022 (heure d'événement non fournie), seuil temporel de recherche à minuit UTC, trois fenêtres non chevauchantes prédéfinies, indépendantes du diagnostic prédictif. Pas d'étiquette de dynamique physique.
- before (2022-02-28T00:00:00+00:00): eligible, F1=saturation, F2 statut=ok, verdict_ref_hypothese=indéterminé (porte C4).
- around (2022-03-02T16:00:00+00:00): sensor_nonfinite, F1=N/A, F2 statut=N/A, verdict_ref_hypothese=N/A.
- after (2022-03-05T08:00:00+00:00): eligible, F1=saturation, F2 statut=ok, verdict_ref_hypothese=indéterminé.

F2 Bboot/Biaaft/Bperm=3 et sans stress : contrôle réduit, non équivalent au calcul la configuration pleine. Aucun maintien de la couverture en supprimant les groupes invalides. Toutes les reconnaissances de seuil sont descriptives, faute de référence physique annotée.

## Audit et reproduction
Moteur SHA-256 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67 inchangé. Gel des modèles SHA-256 2982850dc7cb7f5e0e264a95737bb12e1545b01f11c9d496fd426c8b7e97f199. Inferences en l'absence des références : 94 politiques paramétrées à l'octet, sélection et prédictions reproduites sur les seules entrées. Deux batteries natives recalculées indépendamment, premières/dernières fenêtres fixées avant score. Un rejeu des données sources reconstitue la qualification et les tranches, l'ajustement développement, scores, résultats et audit; réutilise les batteries archivées et **ne constitue pas** un deuxième recalcul exhaustif des 378 batteries ou 2268 axes.
```sh
# Depuis S32/real/, en conservant l'arborescence de recherche et le monolithe S28/architecture gelé
sha256sum -c GEL.sha256
sha256sum -c CODE.sha256
python fetch.py
python run.py extract
python run.py native --workers 3
python run.py freeze
python run.py score
python run.py audit
python run.py replay --out /tmp/s32-real-replay
sha256sum -c MANIFEST_SHA256
```
Les fichiers bruts externes sont obtenus à nouveau par le fetch et vérifiés par hash. Les procédures historiques de S31, les cinq échecs S30, et le monolithe V2.5.4 ne sont pas modifiés. 
