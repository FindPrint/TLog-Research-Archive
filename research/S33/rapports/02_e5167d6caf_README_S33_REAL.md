# S33-R — Validation réelle distante : PurpleAir & EPA

**Verdict : non-adoption de la fusion robuste.** Réserve géographique de quatre villes avec références co-localisées : l'erreur moyenne de prédiction de l'erreur est 2,1750 µg/m³ contre 1,5411 pour le modèle simple historique, soit +41,13 % d'erreur; contre 1,8954 pour le simple robuste (+14,75 %). Réduction modérée face à la fusion historique (2,3050), mais aucune supériorité sur les modèles simples. Aucune règle ni classe de la théorie n'a été modifiée.

## Origine et contrôle d'indépendance

- Source primaire : [Barkjohn, Holder, Frederick, Clements (2022), Sensors 22, 9669](https://doi.org/10.3390/s22249669), [texte intégral, tables 1 et 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9784900/); [correction 2024](https://doi.org/10.3390/s24247871).
- Jeu EPA [10.23719/1528138](https://catalog.data.gov/dataset/dataset-correction-and-accuracy-of-purpleair-pm2-5-measurements-for-extreme-wildfire-smoke) ; archive 71 582 956 octets, SHA-256 `f235f42a2d2d8c3e9730c14daffd6c0387977b082b0c0fc948d232d66933b421`. CRC intègre; CSV intérieur SHA-256 `84edd2527ff5598a0674824aee196036db3602416461982d4322cdb12a0bcd29`.
- 1 513 776 lignes éditoriales, 126 148 lignes après restriction à une des 12 versions (LOSO-C); les 12 versions ont exactement le même hash des six champs d'entrée (tri, y compris métadonnée moniteur, hors référence). Aucune colonne corrigée par l'étude n'est utilisée. Le jeu contient 27 ID et 27 appellations de villes/situations, liées à 25 noms de villes sans suffixe _S.
- Référence indépendante **instrumentale**, pas vérité exacte absolue : FEM ou autres moniteurs selon site; EPA signale notamment la non-linéarité de certains moniteurs de référence, et a exclu plusieurs points en amont. Les entrées PA cf1 et RH sont deux flux du même PurpleAir ; ils ne sont pas deux appareils indépendants. Les historiques horaires sont déjà filtrés (accord A/B, qualification des mesures). Destruction de signal/absence des points antérieure à notre étude : impossible d'évaluer toutes les erreurs brutes d'acquisition.
- Rouen 2022–23 réutilise les ID ASE4–13 de S32; non retenu comme indépendance de nouveaux appareils. Jeu EPA 24h national 2021 (10.23719/1522388) inspecté en structure avant gel, sans score de réserve; 49 ID mais seulement cinq régions d'État avec fenêtres de 64 jours et flux choisis sur FEM; non retenu pour manque de groupes. SHA archive alternative `121b6978ac8a926aca710c9d7b5626245f8176cfd04e3b78c4f061b22734d63e`.
- Le jeu utilisé est indépendant des jeux TLog antérieurs. Aucun recouvrement avec Rouen, TIC, PULSE, BROAD, etc. revendiqué. Toutefois cette analyse d'un jeu public n'est pas un test organisé à l'aveugle par un laboratoire externe. La réserve est interne et géographique, non assurance d'indépendance météorologique.

## Corpus et contrat de données

Fenêtres de 128 heures contiguës, 256 valeurs lues (PA et RH). Grille stricte sans compaction des trous, ni changement du moniteur. Sélection à distance régulière dans la liste des blocs admissibles, maximum six par ID, sans observation de la cible. 98 fenêtres / 12 544 heures appariées, 25 088 entrées. Aucune heure n'est revendiquée comme unité indépendante. Tous les 27 ID restent au registre, même ceux sans bloc complet; 5 sources proches fumée (El Portal, Forks of S., Hoopa, Oroville, Tulelake) et 3 fumée co-localisées (Happy Camp, Oakley, Pinehurst) n'ont aucun bloc de 128h. Missoula_S et RTP_S, quoique disposant de blocs, sont exclus pour ne pas contaminer la comparaison entre villes. Les dates peuvent se chevaucher entre différents capteurs/villes.

| Phase | Villes | Fenêtres | Référence complète |
|---|---:|---:|---:|
| Apprentissage | 6 | 34 | 34 |
| Calibration | 3 | 18 | 18 |
| Réserve principale co-localisée | 4 | 24 | 24 |
| Réserve secondaire proximité (non-co-localisée) | 4 | 22 | 22 |

Apprentissage OOF du décodeur PA/RH, laisser une ville dehors pour cible MAE d'apprentissage, puis décodeur train final testé sur villes réservées. MAE réelle du décodeur en réserve 3,3467 µg/m³ (cible de prédiction au niveau fenêtre), contre 1,3315 en apprentissage hors ville. Un seul cas avec erreur vraie >5 µg/m³ sur 24; ce seuil est illustratif et non réglementaire. La prédiction de l'erreur n'est pas estimation de probabilité; Brier non calculé faute de modèle probabiliste préenregistré. Les acceptations au seuil de calibration sont en plus comparées à rang k=12. Les prédictions log1p de ridge sont transformées en unités d'origine; valeurs négatives ramenées à 0 selon protocole.

## Résultats principaux

| Méthode | MAE de prédiction d'erreur (µg/m³) | Acceptés/24 | Au-dessus de 5 parmi acceptés | Au-dessus de 5 parmi les 12 meilleurs |
|---|---:|---:|---:|---:|
| Médiane apprentissage | 2,2259 | 24 | 1 | 0 |
| Simple historique | **1,5411** | 9 | 0 | 0 |
| Simple robuste | 1,8954 | 12 | 0 | 0 |
| Fusion historique | 2,3050 | 11 | 1 | 1 |
| Fusion SD valeurs valides | 2,2978 | 11 | 1 | 1 |
| Fusion robuste canonique | 2,1750 | 8 | 0 | 1 |
| Fusion robuste deux orientations | 2,1753 | 8 | 0 | 1 |
| Fusion robuste sans garde de groupes | 2,1750 | 8 | 0 | 1 |
| Fusion robuste sans contradictions | 2,1749 | 8 | 0 | 1 |
| Fusion robuste sans axes | 2,1074 | 7 | 0 | 1 |
| Remplacement ancres par Tlog (n fixe) | 2,1751 | 8 | 0 | 1 |
| Raw seulement ajouté | 2,1157 | 8 | 0 | 1 |
| Ancres seulement ajoutées | 1,8934 | 3 | 0 | 0 |
| Contradictions seulement ajoutées | 1,8990 | 5 | 0 | 0 |
| Diagnostics ajoutés | 1,9149 | 12 | 0 | 0 |
| Axes ajoutés | 2,0307 | 10 | 0 | 0 |
| LOO ajouté | 1,9490 | 6 | 0 | 0 |
| Tlog seul ajouté | 1,8881 | 5 | 0 | 0 |

Aucun des 15 masques de classes non vides ne bat le simple robuste (masque 00). Meilleure addition individuelle exploratoire VisibilityGraph 1,8661, légère amélioration vs simple robuste, inférieure au simple historique; pas de promotion ni multiplicité traitée comme confirmation. 95 modèles gelés + médiane de référence : 16 masques (dont vide), 29 ajouts/29 suppressions des **champs bruts** (les LOO et autres modalités sont analysées séparément), ajouts/suppressions des flux natifs par rôle, comparaison de normalisations/axes/relations. Les ablations gardent toutes les lectures du comparateur simple, elles mesurent l'information ajoutée des signatures sans réduction d'instrumentation. Deux flux seulement : aucune interaction de trois *flux indépendants* n'est testable ici.

Critères gelés : trois vrais sur six (couverture >=30 %, risque observé <=10 %, quatre groupes de réserve), trois faux (gain >=5 % sur chacun des simples, amélioration dans chaque ville). Le risque observé 0/8 est peu informatif en présence d'une seule fenêtre mauvaise; risque par ville fragile, zéro décision non assimilé à succès. À rang fixe, simple 0/12 erreurs graves contre fusion robuste 1/12. La comparaison par ville montre dégradation sur Atascadero, Edmond, Phoenix, légère amélioration Cedar Rapids; aucun ajustement après réserve.

Proximité non-colocalisée : 22 fenêtres, quatre sites. MAE vraie du décodeur 5,7464; MAE de prédiction d'erreur simple historique 4,4176, simple robuste 4,4534, fusion robuste 5,0062 (fusion historique 5,1175); les écarts spatiaux réels peuvent expliquer une partie des écarts. Contradiction seule 4,2364 exploratoire, ne valide ni causalité ni fiabilité pure car collocation absente. Aucune adoption.

## Information de qualification : le cas de Phoenix

Fenêtre réservée 31 décembre 2019 13:00 → 5 janvier 2020 20:00 (début/fin tels qu'archivés; heure civile source), moniteur TEOM 1405-DF. Erreur vraie du décodeur **17,1433 µg/m³**. Prédictions : simple historique 21,9731, simple robuste 2,6082, fusion historique 0, fusion robuste 1,2629, fusion robuste sans axe 1,4060. L'étendue du décodeur (284,817 µg/m³) a un z robuste non borné de 58,515; les cinq plus grandes valeurs non bornées sont des caractéristiques simples de cette même fenêtre. L'amplitude qu'une méthode robuste traite comme hors domaine peut être précisément celle qui signale une véritable erreur élevée. Le statut hors domaine est conservé avec les valeurs brutes. Le plafonnement n'est donc pas intrinsèquement une amélioration : il peut **masquer** un cas informatif. Ne pas interpréter cette association comme preuve que le plafonnement est l'unique cause (changements de normalisation et indicateurs joints). La fusion historique échoue aussi sur ce cas. Une politique d'abstention explicite face à une extrapolation non qualifiée est une hypothèse à geler et tester sur nouvelles données, non réévaluer ce même cas comme réussite après correction.

| Qualification | Historique, deux orientations | Robuste canonique |
|---|---:|---:|
| Champs modèle | 202 | 190 |
| Champs qualifiés par règles propres | 138 | 118 |
| Champs non qualifiés | 64 | 72 |
| Champs valides mais non qualifiés (cellules réserve) | 1205 | 1373 |
| Cellules qualifiées avec abs(z)>8 en réserve | 11 | 11 |
| Max abs(z) non borné | 95,03 | 58,52 |

Les 12 contrastes canoniques sur les deux flux ont 20–34 valeurs valides dans six groupes train. Contrairement au cas Rouen (deux valeurs valides), aucun n'est supprimé par le seuil de support. La variante sans minimum de trois groupes ne change pas les prédictions ici; le regroupement n'est **pas** démontré utile sur ce banc. Les inverses algébriques sont toujours archivés, mais leur exclusion canonique ne donne pas d'amélioration opérationnelle significative ici. Les ancres ne sont pas des grandeurs physiques interchangeables : les différences signées restent descriptives. La dispersion robuste est une échelle relative sur l'apprentissage, non incertitude physique ni précision de capteur. L'apprentissage de chaque champ conserve n valides, nombre de villes, médiane, échelle, dispersion réelle, bornes min/max et statut; les événements hors échelle et non qualifiés sont enregistrés pour audit.

## Pipeline natif

- Moteur V2.5.4 vérifié par SHA-256 `631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67`; aucun changement de moteur.
- 196 batteries distinctes (= 98 fenêtres × 2 flux), 5684 cases, 5459 non-None (incluant le champ catégoriel), 4311 effets LOO numériques disponibles, 1932 différences signées disponibles sur 2352, C1–C3 196/196, C4 dimension spectrale 126/196. Les quatre diagnostics disponibles pour 196/196 chacun. 196 orientations axe contrôle→cible, résultats intégraux conservés. F1/F2 non utilisés comme classificateur de vrais régimes.
- Panneau exploratoire fixé sur le premier bloc Topeka, variation PA maximale entre indices 48–79 (événement à index 75, pas de vérité de rupture indépendante), trois tranches 48h avant/autour/après pour deux flux, six F1 et six F2. F1 six saturations (formule de référence); F2 quatre « pas de plateau », deux « indéterminé (porte C4) ». C4: deux non-applicables, deux DEGRADED, deux FAIL. Les paramètres B3 ne permettent pas une validation statistique d'une loi; B_boot=3, B_iaaft=3, B_perm=3, pas de stress. Pas de conclusion physique à partir de ces divergences. Le fichier contient tous les résultats et statuts, y compris les échecs.
- Le T_log des ancres à n=128 fixe est une transformation affine; il n'ajoute pas une variable indépendante et a été exclu de la fusion canonique, mais est archivé et testé en remplacement.

## Reproductibilité et limites

Depuis la racine du dossier cumulatif, moteur à son emplacement S28/architecture et scripts dans S33/real :

```sh
sh S33/real/fetch_source.sh
cd S33/real
sha256sum -c GEL.sha256
python run.py extract
python run.py native --workers 3
python run.py fit
sha256sum results/LOCK.json
python run.py score
python run.py audit
sha256sum -c MANIFEST.sha256
```

Ne pas écraser les sorties archivées pour valider une nouvelle version; fournir `--out` vers un nouveau dossier à toutes les étapes si nécessaire. Le jeu source entier n'est pas copié dans le ZIP; les tranches observées sélectionnées (X.npy et Y_reference.npy) le sont, avec registre des dates et source versionnée. Le fichier `source/smoke_dict.docx` est le dictionnaire fourni par l'EPA; `source/dict.docx` celui du premier jeu alternatif inspecté. Le hash du CSV complet a été vérifié, mais ce n'est pas un hash publié par le fournisseur (il est calculé lors du téléchargement); il sert à reproduire ce téléchargement précis, non à certifier les conditions de mesure.

Gel du protocole et du code avant score; correction explicite des clés d'axe avant ajustement, pendant calcul batteries, sans voir les résultats de réserve; voir PREMODEL_AMENDMENT.md, GEL_initial.sha256 et script initial. LOCK_BEFORE_SCORE.sha256 vérifié après score. 95 modèles ajustés uniquement en train, seuils médianes sur calibration sans vérité, référence absente en inférence. Rejeu d'extraction (source, registre, ledger, X, Y) identique; 95 prédictions sans référence identiques; 2/196 batteries et 4/196 orientations recalculées, concordance exacte; six fichiers de score/fit/qualification à l'octet. Les 196 batteries/axes complets et les six panneaux F1/F2 ne sont **pas** intégralement rejoués une deuxième fois (le calcul initial est complet). Environnement Python 3.12.16, numpy 2.3.5, scipy 1.17.0, pandas 2.2.3.

**Aucune loi nouvelle, aucun détecteur universel de fiabilité, aucune vérité physique de stabilité.** Le résultat négatif est conservé. S33-R est une expérience d'application de signatures à la fiabilité d'un décodeur sur observations réelles filtrées; quatre groupes de réserve ne suffisent pas pour des conclusions générales.
