# S31-A — Réplication indépendante sur PULSE, ancres seules contre comparateur simple

**Campagne réelle (rejeu masqué hors ligne), monolithe V2.5.4 gelé. Aucune modification théorique ou logicielle du monolithe.**

**Verdict primaire : non-confirmation de l’avantage des ancres selon le protocole gelé**.

## 1. Données, sélection et chronologie

PULSE, Wolin Liang et al., [article](https://arxiv.org/abs/2611.39720), [fiche du dépôt](https://huggingface.co/datasets/velvet-pine-22/PULSE), [révision épinglée](https://huggingface.co/datasets/velvet-pine-22/PULSE/tree/4317a10eb6bb6b5af2b9512660221b1fe6d451cb), DOI 10.57967/hf/11314. Données CC BY-NC 4.0 avec restrictions d’utilisation supplémentaires; étude non commerciale privée, sans identification ni inférence sensible. Le dépôt ne contient ici aucun CSV complet ni vidéo. Les tranches scalaires dérivées choisies servent exclusivement à l’audit scientifique et restent soumises aux conditions de source.

Le manifeste épinglé de S30, vérifié contre son identifiant Git, donne exactement 27 volontaires avec scénario s1, IMU + pression et >500 points, tous annotés. Le fichier pool27.json annoncé dans la documentation courante n’est pas dans cette révision (404 au chemin consulté); reconstruction déterministe depuis recordings.csv, sans changer de version. Les 12 volontaires déjà utilisés par S30 sont définitivement exclus : v1, v2, v3, v5, v11, v12 (apprentissage), v13, v22 (calibration), v23, v24, v25, v26 (test/test exploratoire). Réserve v27–v41, 15 personnes, 10 centres fixés par personne, 150 décisions prévues, aucune substitution. La sélection a été gelée avant téléchargement des fichiers réservés.

Fichiers réservés vérifiés par taille + empreinte LFS ou Git blob + SHA-256 : **45/45**; enregistrements lisibles selon le prétraitement historique : **15/15**; référence disponible **150/150**. Journal complet des échecs dans download_status.json et qualification.json. Les fichiers source restent reproduisibles via fetch.py.

La cible est la moyenne, sur les 64 instants suivants, de la somme des 25 taxels droits R1–R25 en unités livrées (g-force constructeur), pas une force quantitativement calibrée ni une vérité de stabilité physique. Le papier §E.3 décrit la tare à vide sans force de calibration quantifiée.

## 2. Protocole gelé et budget

Le moteur natif et le modèle S30 sont vérifiés par SHA-256. Les prédictions des 40 fenêtres historiques S30 sont reproduites exactement avec LOCK.pkl, sans appeler fit(). Le contraste exploratoire historique par personne était +14,8492 (v23), −0,4243 (v24), −8,6127 (v25), +2,8145 (v26) : deux gains sur quatre, moyenne +2,1567 g-éq. Aucune réoptimisation de ces valeurs.

Budget primaire : 4 × 64 normes d’accélération WT0–WT3 en aperçu, puis exactement 64 valeurs du capteur WT0 et 64 du capteur WT1, WT2 ou WT3 sélectionné. Total 384 observations scalaires de grille par décision valide. Sélection sur le premier aperçu seulement, prédiction en aval sur WT0 et le capteur choisi; les deux prédicteurs utilisent le même modèle aval S30. Ancres seules signifie simple + quatre ancres natives, et non ancres privées de tout comparateur de base. Les valeurs brutes 29 champs, la fusion enrichie par contradictions, C4 indirect, le choix fixe, le choix pseudo-aléatoire et deux politiques simples sont secondaires gelés. Pas de rechoix en cas de signal absent. Une décision sans aperçu valide ne révèle pas de canal; une révélation invalide ne donne pas de prédiction.

Aperçus valides : 150/150. Les coûts sont des observations de grille identiques, pas des unités énergétiques ni des mesures indépendantes à 100 Hz effectifs.

## 3. Résultat principal par unité indépendante

| Volontaire | Fenêtres appariées | MAE ancres | MAE simple | gain simple − ancres |
|---|---:|---:|---:|---:|
| v27 | 10/10 | 74.83610 | 74.01787 | -0.81824 |
| v28 | 10/10 | 127.80274 | 164.40982 | 36.60708 |
| v29 | 10/10 | 55.53236 | 66.53795 | 11.00559 |
| v30 | 10/10 | 70.07286 | 68.02192 | -2.05094 |
| v31 | 10/10 | 170.45159 | 59.55231 | -110.89928 |
| v32 | 10/10 | 52.71438 | 51.88511 | -0.82927 |
| v33 | 10/10 | 58.09922 | 56.97266 | -1.12656 |
| v34 | 10/10 | 86.92592 | 72.43113 | -14.49479 |
| v35 | 10/10 | 63.66608 | 63.66608 | 0.00000 |
| v36 | 10/10 | 85.73475 | 102.11501 | 16.38026 |
| v37 | 10/10 | 88.51560 | 109.43241 | 20.91681 |
| v38 | 10/10 | 139.99029 | 139.01520 | -0.97509 |
| v39 | 10/10 | 63.07814 | 26.15076 | -36.92738 |
| v40 | 10/10 | 139.47444 | 159.37311 | 19.89868 |
| v41 | 10/10 | 66.44484 | 60.41985 | -6.02498 |

**15 personnes indépendantes / 150 paires de fenêtres.** MAE moyenne par personne, ancres **89.55595** vs simple **84.93341**. Gain positif = meilleure performance ancres : -4.62254, soit -5.44 %. Intervalle bootstrap apparié 95 % par personne, 10 000 tirages : [-23.35714 ; 9.29367]. Signes : 5 favorables, 9 défavorables, 1 nuls; test exact unilatéral des signes p=0.9102173. Les 150 fenêtres ne constituent pas 150 individus indépendants. Les très fortes dégradations de certaines personnes (v31 notamment) font partie du test et ne sont pas retirées.

| Critère préétabli | Satisfait |
|---|---|
| CI_lower_positive | NON |
| anchor_op_coverage_ge40pct | OUI |
| equal_half_MAE_noninferior | NON |
| paired_min120 | OUI |
| relative_gain_ge5pct | NON |
| sign_p_le05 | NON |
| subjects_min10 | OUI |

Couverture calibrée ancres (seuil S30 fixe, avant observations de S31) : 60.67 %. À la moitié du pool apparié, sélection descriptive par confiance de chaque politique : ancres 69.81702 contre simple 66.96423 (75 décisions chacune). Ce classement rétrospectif ne remplace pas le seuil opérationnel.

## 4. Comparateurs secondaires et coûts

| Politique | Prédictions / 150 | Références appariées | MAE brute | Demi-couverture MAE | Acceptés seuil gelé | Acceptés connus | MAE acceptés | Seuil de confiance gelé |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| C4_indirect | 150 | 150 | 106.10384 | 71.26589 | 79 | 79 | 79.83366 | 25.24390 |
| anchors | 150 | 150 | 89.55595 | 69.81702 | 91 | 91 | 83.42108 | 27.32596 |
| combined | 150 | 150 | 101.99263 | 104.51230 | 33 | 33 | 72.81244 | 8.17251 |
| fixed | 150 | 150 | 82.74549 | 77.51553 | 48 | 48 | 85.33051 | 44.19176 |
| max_sd | 150 | 150 | 95.14047 | 72.28250 | 51 | 51 | 58.02204 | 29.14342 |
| min_corr | 150 | 150 | 96.78979 | 76.48359 | 69 | 69 | 77.69259 | 54.45523 |
| random | 150 | 150 | 99.36596 | 78.95722 | 79 | 79 | 79.18300 | 44.63354 |
| raw | 150 | 150 | 102.53900 | 68.22434 | 33 | 33 | 76.23756 | 8.78567 |
| simple | 150 | 150 | 84.93341 | 66.96423 | 79 | 79 | 64.18788 | 25.61947 |

Diagnostic WT0 seul, budget inférieur : MAE 122.13940 (n=150). Oracle rétrospectif inaccessible au décideur : MAE 49.58476 (n=150). Ces deux valeurs ne constituent pas des comparaisons déployables à coût identique.

## 5. Qualification des flux, synchronisation et limites

| Volontaire | Grille exacte IMU/pression | n grille | n déclaré | pression lignes natives (métadonnée) | aperçus valides | références connues |
|---|---|---:|---:|---:|---:|---:|
| v27 | True | 5447 | 5447 | 9558 | 10 | 10 |
| v28 | True | 4271 | 4271 | 35636 | 10 | 10 |
| v29 | True | 6405 | 6405 | 46877 | 10 | 10 |
| v30 | True | 11870 | 11870 | 28701 | 10 | 10 |
| v31 | True | 4467 | 4467 | 18787 | 10 | 10 |
| v32 | True | 4435 | 4435 | 51513 | 10 | 10 |
| v33 | True | 5186 | 5186 | 22348 | 10 | 10 |
| v34 | True | 3997 | 3997 | 21318 | 10 | 10 |
| v35 | True | 2499 | 2499 | 36402 | 10 | 10 |
| v36 | True | 10921 | 10921 | 51983 | 10 | 10 |
| v37 | True | 10969 | 10969 | 31765 | 10 | 10 |
| v38 | True | 3468 | 3468 | 34812 | 10 | 10 |
| v39 | True | 5031 | 5031 | 22131 | 10 | 10 |
| v40 | True | 2952 | 2952 | 31101 | 10 | 10 |
| v41 | True | 12141 | 12141 | 31348 | 10 | 10 |

La fiche PULSE indique un alignement par horodatages de début et rééchantillonnage à 100 Hz, sans déclenchement matériel commun. Les métadonnées donnent début/fin et nombres de lignes, non les horodatages natifs de chaque mesure source nécessaire pour borner la portée de l’interpolation. La grille fournie exacte ne certifie donc ni synchronisme physique à 10 ms, ni un budget de mesures physiquement indépendantes, ni une acquisition véritablement prospective. Un rééchantillonnage peut notamment exploiter des points physiques voisins situés après la borne. Cette expérience est exclusivement un rejeu hors ligne de masquage, sans pilotage de capteur. Les erreurs instrumentales ou l’état latent réel ne sont pas des labels de ce banc.

D’après timing_diagnostic.json, la cadence moyenne des lignes originales de pression calculée par (n-1)/(fin-début) sur les métadonnées vaut entre 13.10 et 16.06 lignes/s, médiane 15.47, très en deçà des 100 points/s exportés. Il ne s’agit ni d’une fréquence matérielle garantie ni d’une mesure d’indépendance statistique.

Calculs natifs réellement exécutés : 600 batteries distinctes de n=64; ancres C1–C4 calculables respectivement [600, 600, 600, 392]; diagnostics calculables {'autocorr_lag1': 600, 'sample_en_vs_perm': 582, 'spectral_non_flat': 600, 'time_reversal_asymmetry': 600}. Disponibilités de chacun des 28 champs numériques et SpectralRegime :

| Champ | Disponible |
|---|---:|
| BoxCounting | 600 |
| CorrelationD2 | 67 |
| DFA_Dim | 600 |
| FisherInfo | 600 |
| GraphDimension | 600 |
| Higuchi | 600 |
| Hurst | 600 |
| HurstRS_Raw | 600 |
| InformationD1 | 600 |
| Katz | 600 |
| LZ76_Witness | 600 |
| LevinaBickel | 600 |
| LocalPCA | 600 |
| MFA_Dim | 260 |
| MaxLyapunov | 260 |
| MultifractalDeltaAlpha | 600 |
| PCAIntrinsic95 | 600 |
| PermutationEntropy | 600 |
| Petrosian | 600 |
| SampleEn | 600 |
| Sevcik | 600 |
| SingularityFmax | 600 |
| SpectralBeta | 600 |
| SpectralDimension | 392 |
| SpectralDimensionBruteInfo | 600 |
| SpectralR2 | 600 |
| SpectralRegime | 600 |
| TwoNN | 600 |
| VisibilityGraph | 600 |

Les indisponibilités sont conservées comme null, jamais interprétées comme zéro physique. Les profils natifs servent à la sélection des mesures, pas à une classification de régimes. Pas de F1/F2 ni d’ablation expérimentale indépendante reconfigurée dans cette branche de réplication : le calcul original S30 reste strictement gelé. Les autres branches S31 traitent les interactions et ablations.

## 6. Reproductibilité, traçabilité et périmètre des vérifications

- Prévisions et agrégats S30 reproduits à l’octet près avec le modèle archivé, sans réentraînement.
- Extraction depuis les sources épinglées et rangement des tranches, caractéristiques en cache, prévisions, métriques et audit S31 rejoués.
- Recalcul natif indépendant limité aux deux aperçus préétablis : [{'id': 'v27:0', 'status': 'exact'}, {'id': 'v41:0', 'status': 'exact'}]. Pas de deuxième exécution de l’ensemble des batteries natives.
- Empoisonnement de la vérité, de la disponibilité des révélations et des valeurs futures : décisions et confiances inchangées. Rejeu par politique avec seuls WT0 et capteur choisi disponibles : toutes prédictions retenues identiques.
- MANIFEST_SHA256 couvre le dossier livré; GEL.sha256 couvre le protocole; CODE.sha256 couvre la version du programme évalué. Les métadonnées, checksums et scripts permettent une relecture indépendante.

Depuis la racine de l’archive cumulative après extraction :

```bash
cd S31/pulse
sha256sum -c GEL.sha256
sha256sum -c CODE.sha256
sha256sum -c MANIFEST_SHA256
PYTHONDONTWRITEBYTECODE=1 python replay_cached.py   # hors ligne, sans refit, depuis les tranches dérivées
python fetch.py                                  # source externe épinglée, données brutes hors dossier livré
PYTHONDONTWRITEBYTECODE=1 python replicate.py replay # rejeu des sources + modèle, 2 recalculs natifs
```

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, scikit-learn 1.8.0. Les modules historiques proviennent du parent S30, et le moteur natif V2.5.4 de S28 dans l’archive cumulative. Les binaires .npy constituent les seules tranches scalaires dérivées; données bulk jamais empaquetées.

SHA-256 du résultat S31-A : `e3b1e076262c94aa4ab3b55fc4644ce68dc2aad878548f32b0bba6105fdf2cd4`.

## 7. Interprétation scientifique

Le gain ne satisfait pas les critères gelés. S31-A ne justifie ni l’adoption des ancres comme sélecteur universel, ni une correction du noyau, ni une sélection après coup d’une politique secondaire. Les données réelles restent une contrainte de falsification importante pour l’hypothèse de fiabilité observationnelle.

La mesure de pression est une référence enregistrée sur une autre modalité, pas une vérité indépendante de force calibrée ni une observation du chaos. Le résultat ne montre aucune classe physique supplémentaire. Les contradictions et ancres doivent être interprétées comme des observables descriptifs de la relation entre signaux, et pas comme des garanties de connaissance physique.
