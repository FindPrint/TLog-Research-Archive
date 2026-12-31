# S38-R — Atlas de transformations sur capteurs chimiques réels

Source UCI, Ziyatdinov & Fonollosa (2015), [Gas sensor array under flow modulation](https://doi.org/10.24432/C5BG7G), CC BY 4.0. Acquisition de 58 expériences, 16 capteurs, 25 Hz, 5 min, retrait décrit de la source gazeuse à 180 s. Les concentrations d’exposition sont nominales et ne remplacent pas une série de référence instantanée indépendamment mesurée. L’analyse de la récupération est confondue avec le temps, les cinétiques des capteurs et la ventilation. Les transformations gain/offset/bruit/quantification/filtre sont rétrospectives sur une mesure réelle, jamais présentées comme des manipulations instrumentales réellement effectuées. Source brute non incluse, récupération avec fetch.sh et empreinte SHA-256. Les tranches privées dérivées sont conservées; aucun fichier brut redistribué publiquement sans décision du parent.
## Échantillonnage et budget
2 expériences non-air choisies par hash pour chacun des quatre jours, 8 expériences au total. J1–2 développement, J3–4 réserve (4 chacune; même instrument/laboratoire). Capteurs 1 et 9, 13 conditions, 208 batteries. Les capteurs d’une même expérience et les transformations appariées ne sont pas indépendants. Durée et cadence à nombre de lectures variable : la différence de Tlog doit être décomposée; ne pas assimiler ces variantes à un test à budget identique. Signatures sur flux indexés également, pas de prétention à la correction d’unité temporelle universelle.

- J1, échantillon 18, expérience 124, acétone/éthanol nominales 0.0/1.0 vol.%, day-1-morning.
- J1, échantillon 8, expérience 107, acétone/éthanol nominales 0.1/0.3 vol.%, day-1-morning.
- J2, échantillon 25, expérience 132, acétone/éthanol nominales 0.3/0.1 vol.%, day-2-morning.
- J2, échantillon 36, expérience 146, acétone/éthanol nominales 0.3/0.1 vol.%, day-2-afternoon.
- J3, échantillon 45, expérience 158, acétone/éthanol nominales 0.0/0.1 vol.%, day-3-morning.
- J3, échantillon 42, expérience 155, acétone/éthanol nominales 0.0/0.3 vol.%, day-3-morning.
- J4, échantillon 55, expérience 172, acétone/éthanol nominales 1.0/0.1 vol.%, day-4-afternoon.
- J4, échantillon 56, expérience 178, acétone/éthanol nominales 1.0/0.1 vol.%, day-4-afternoon.

## Calculs natifs et disponibilité

5771/6032 champs non-None (29 champs dont SpectralRegime catégoriel), ancres disponibles [np.int64(208), np.int64(208), np.int64(206), np.int64(105)], diagnostics {'autocorr_lag1': 208, 'sample_en_vs_perm': 208, 'spectral_non_flat': 208, 'time_reversal_asymmetry': 208}, contrastes d’ancres évaluables 1868/2496. 528/528 axes orientés évaluables (statistique descriptive, pas causalité), masques de classes 3328, 6032 ajouts isolés et autant de retraits/replacements en ancres, 6 panneaux F1/F2 B=3 {'F1': {'saturation': 6}, 'F2': {'saturation': 1, 'pas de plateau': 5}}.
Les masques de classes recalculent les ancres natives, mais ne recalculent ni les mesures ni la physique. Les ancres descriptives sont disjointes par construction (C4 n’est pas une variable d’ajustement inter-classes). Aucune interaction physique démontrée par masquage. Le tableau complet C4 seul/joint est dans summary.json et tous les masques dans native.json. Les axes base→variante utilisent la position relative commune et excluent cadence/durée dont les longueurs diffèrent. Le pré/post n’est pas simultané.

## Rang et sensibilité signée des matrices

| Représentation | Champs communs | Rang dev / held | Rang relatif 10% dev / held | Résidu après hors nuisance dev / held |
|---|---:|---:|---:|---:|
| anchors | 3 | 3 / 3 | 3 / 3 | 0.4262 / 0.7473 |
| contrasts | 6 | 3 / 3 | 2 / 2 | 0.01591 / 0.02785 |
| raw | 25 | 7 / 7 | 4 / 5 | 0.2975 / 0.2781 |
| simple | 7 | 7 / 7 | 2 / 2 | 0.2739 / 0.2452 |
| tlog | 3 | 3 / 3 | 3 / 3 | 4.26e-16 / 1.729e-16 |
Échelles robustes gelées sur développement uniquement. Matrices calculées sur champs complets des deux phases (sélection de disponibilité descriptive, sans entraînement sur réserve). Rang relatif = nombre de valeurs singulières dépassant 10% du maximum; résidu = norme relative de la réponse mesurée après retrait non représentée par les directions nuisance au même seuil, pas certificat d’identification. Le masque commun peut exclure C4 et des champs instables; le détail est dans atlas.json. Les contrastes inverses sont des doublons algébriques; augmenter leur nombre n’augmente pas le nombre de dimensions indépendantes.

### Transférabilité des directions (cosinus développement/réserve)

| Représentation | Gain | Offset | Bruit | Quant. | Filtre | Cadence | Durée | Après |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| anchors | 1 | NA | 0.9977 | 0.9991 | 0.9987 | 0.968 | 0.8932 | 0.8867 |
| contrasts | 1 | NA | 0.998 | 0.9991 | 0.9991 | 0.9855 | 0.859 | 0.864 |
| raw | 1 | -0.971 | 0.97 | 0.9925 | 0.8518 | 0.7249 | 0.9805 | 0.9869 |
| simple | 0.9957 | 1 | 0.9845 | 0.9908 | 0.9992 | 0.9742 | 0.9939 | 0.9968 |
| tlog | 1 | NA | 0.9968 | 0.9992 | 0.9995 | 0.9847 | 0.9909 | 0.9103 |
Le cosinus est descriptif à quatre expériences par phase; une direction nulle ne fournit pas d’angle défini. Un cosinus défavorable n’établit ni défaillance physique ni preuve d’indépendance. Les matrices et singular values complètes sont archivées.

### Invariance numérique des champs bruts (paires finies, toutes observations des deux capteurs)

| Transformation | Dev invariant/évaluable | Held invariant/évaluable |
|---|---:|---:|
| around | 15/210 | 9/209 |
| after | 19/210 | 14/209 |
| cadence | 20/214 | 22/211 |
| duration | 21/213 | 22/209 |
| gain10 | 209/214 | 204/211 |
| gain20 | 209/214 | 206/211 |
| offset | 214/214 | 210/211 |
| noise | 11/212 | 12/208 |
| quant | 9/204 | 12/203 |
| filter | 28/208 | 34/209 |
| gain_offset | 209/214 | 204/211 |
| gain_noise | 14/214 | 13/210 |
Le test d’invariance est une égalité numérique à tolérance relative 1e−8, pas une preuve mathématique de l’invariance générale. Ne pas compter les manquants comme invariants.

### Interactions et différences finies

| Profil | Dev : gain FD / gain-offset / gain-bruit | Held : gain FD / gain-offset / gain-bruit |
|---|---:|---:|
| anchors | 3.61e-13 (26) / 0 (26) / 0.4515 (26) | 3.61e-13 (25) / 1.547e-14 (25) / 0.6275 (24) |
| contrasts | 1.885e-12 (60) / 0 (60) / 0.5184 (60) | 0.02468 (54) / 1.029e-13 (54) / 0.8925 (48) |
| raw | 1.074e-14 (214) / 0 (214) / 0.2428 (212) | 5.684e-15 (211) / 0 (211) / 0.2652 (208) |
| simple | 4.129e-15 (56) / 0 (56) / 0.000889 (56) | 4.631e-15 (56) / 2.995e-16 (56) / 0.001361 (56) |
| tlog | 3.238e-13 (26) / 0 (26) / 0.3807 (26) | 3.238e-13 (25) / 1.524e-14 (25) / 0.358 (24) |
Médianes absolues normalisées, nombre de paires finies entre parenthèses. Les interactions ne sont pas des attracteurs physiques; elles traduisent la réponse non additive de la représentation à des transformations numériques. La décomposition Tlog est vérifiée ligne à ligne avec variation d à n fixé et terme de variation de ln(n). Les valeurs brutes signées par estimateur sont dans raw_signed_summary.json et les réponses normalisées par expérience dans atlas.json.

## Reproductibilité et limites

Aucune cible n’est ajustée sur réserve et aucun modèle de classification n’est entraîné. Le code source, le protocole gelé, les matrices et valeurs détaillées, les empreintes et les audits sont conservés. Rejeu : {'F_panel_direct': 1, 'atlas_exact': True, 'axes_direct': 4, 'axes_paired': 528, 'extraction_exact': ['X.npy', 'rows.json', 'groups.json', 'transform_audit.json'], 'native_direct': 5, 'rows': 208}. Les sources et les expériences sont limitées à un banc, deux capteurs et quatre jours, avec aucune référence indépendante instantanée. Aucune validation d’une nouvelle classe ni preuve universelle. Le contraste mesuré après retrait peut être mélangé aux effets instrumentaux; les axes et contrastes ne constituent pas des preuves causales. Aucun changement du monolithe.


### Verdict de ce banc
Le gain et l'offset préservent presque tous les champs numériques évaluables, contrairement au bruit, à la cadence, à la durée et à la quantification. Sur réserve, gain +20 % : 206/211 paires invariantes; offset : 210/211; bruit : 12/208; retrait de source : 14/209. Les 25 champs bruts complets produisent un rang relatif 10 % de 5 sur réserve contre 2 pour le comparateur statistique simple. Cela ne signifie pas 5 dimensions physiques. Les six contrastes d'ancres évaluables donnent rang 2 (redondance algébrique), et Tlog rang 3. La part de réponse mesurée après retrait restant hors sous-espace nuisances à seuil 10 % est proche de zéro pour Tlog et 0,028 pour les contrastes, mais 0,278 pour les champs bruts et 0,245 pour les statistiques simples. Les trois ancres complètes donnent 0,747, toutefois C4 est exclue de ce sous-espace commun en raison d'indisponibilités. La réponse relative des ancres est moins transférable que celle des champs bruts ou des statistiques simples dans la direction après retrait; pas de garantie d'identifiabilité de cette direction. Aucun avantage causal ni nouveau descripteur adopté.

Un export CSV descriptif de la totalité des réponses signées numériques (atlas_table.csv) est produit par export_atlas.py après la validation du JSON, sans aucun nouvel ajustement; catégorie SpectralRegime conservée dans atlas.json.
