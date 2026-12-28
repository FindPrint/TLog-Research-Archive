# S80-C — Désaccords conditionnels, réponse externe et qualification de l'instrument

**Étude synthétique prospective ; aucun changement de théorie ni de moteur.** Le monolithe V3.2.5 est utilisé à SHA-256 fixe. Chaque unité statistique est un groupe de paramètres indépendant ; dans chaque groupe les deux cas (mêmes paramètres, paramètres modifiés) partagent la même observation A, le même instrument B, les mêmes tirages de bruit et la même calibration. Ce sont des témoins appariés, pas deux groupes indépendants. Ce protocole ne certifie ni chaos, ni transitions physiques universelles.

## Méthode

Le signal générateur est un noyau de réponse contrôlé : amortissement, fréquence et forme (amortissement exponentiel, étiré, doublet en DEV/CAL ; nouvelles familles chirp, deux modes, modulation en HELD). Il représente des réponses scalaires synthétiques, pas une solution démontrée de toutes les équations du mouvement. Les paramètres B sont soit identiques, soit modifiés indépendamment selon une règle fixe. B reçoit gain, offset et filtre causal ; un sous-groupe réservé a en plus une saturation instrumentale. A observe la réponse initiale noyée dans un bruit indépendant. Tous les modèles reçoivent exactement les deux réponses et les deux lectures d'un calibrant connu de 64 échantillons ; aucune vérité latente ou réponse de l'impulsion secondaire n'est utilisée à l'entrée. La cible continue est le contraste de log-énergie lors d'une **autre impulsion**, mesurée avec des phases/amplitudes indépendantes et bruit indépendant. La cible binaire indique une modification des paramètres du générateur et ne suppose pas une importance physique uniforme de la perturbation.

- Trois fenêtres 64/128/256, trois horizons externes 16/64/192 = neuf orientations. Pour un `w`, budget de 2w+128 valeurs scalaires. Comparaison primaire w=128.
- 29 champs conservés individuellement par capteur, unités, masques et catégories. Le modèle riche utilise les caractéristiques statistiques, autocorrélations, AR, bandes spectrales, blocs et compromis simples du signal, descriptifs du calibrant, ainsi que corrélation et erreur d'amplitude entre capteurs.
- Le registre historique à quatre classes est conservé ; la correspondance H8 des quatre familles de champs est C2/C3/C5/C6, C1/C4 sont documentées séparément comme des axes de réponse/confinement descriptifs, C7/C8 sont des qualifications transversales. Les familles typées de grandeur sont explicites. Une moyenne entre grandeurs incomparables n'est jamais construite.
- Le contraste direct est `z_B,j - z_A,j` pour le **même** estimateur nominal, backend et type. Les deux signaux sont distincts et le support peut différer : cette égalité de définition n'est pas une garantie d'identité de l'estimand sous toute instrumentation. Les échelles communes sont apprises sur les cas nuls DEV. Levina–Bickel et MaxLyapunov refusaient les paires non qualifiées ; chaque refus est représenté par un masque.
- Le résidu conditionnel de B est calculé par régression sur le même estimateur A et le contexte de calibration (cas nuls DEV). Une variante prédictive utilise tous les champs A pour prévoir **un seul** champ cible B ; elle ne soustrait pas des unités physiques différentes. Tous les résidus conservent leur signe et leurs coordonnées. Seize permutations appariées de même taille constituent des représentations placebo, sans interprétation métrique. La meilleure selon CAL est gelée. Les contrastes sont des transformations déterministes des données déjà acquises ; ils n'ajoutent pas d'information indépendante. En particulier, `B−A=−(A−B)` n'est qu'une même coordonnée orientée. Les ablations de groupes et de champs sont descriptives.
- C7 : nul nommé « mêmes paramètres du générateur, nuisances instrumentales ». Statistique maximale sur les résidus conditionnels qualifiés et les trois fenêtres, CAL (un nul par groupe) pour rang fini +1. Si moins de dix paires comparables dans une fenêtre, aucune p-valeur n'est attribuée. Le transfert à des géométries et filtres différents peut rompre l'échangeabilité ; le nul n'est pas une preuve de mécanisme physique.
- C8 : calibrant indépendant connu permettant un modèle FIR simple de 4 retards et offset, acceptation si écart RMS ≤ 0,06 et gain somme ≥ 0,2 sur les capteurs. Un calibrant correct n'identifie pas nécessairement toutes les transformations. Les labels de saturation sont externes et servent uniquement à évaluer la qualification.
- Modèles principaux tous de même règle et hyperparamètres (logistique régularisée C=0,05 ; Ridge alpha=10). Prédicteur d'erreurs ajusté sur CAL en utilisant confiance de RAW, C7/C8 et description de contraste. Sur HELD, couverture comparée exactement 50 % selon les rangs et sans consulter les étiquettes. Pas de sélection ou de réajustement après ouverture HELD.

## Protocole et reproducibilité

Le code/protocole, les données synthétiques DEV/CAL, les modèles effectifs, les paramètres de normalisation et les hashes sont scellés avant HELD. Les familles de réserve et graines sont disjointes des données consultées. 72 groupes DEV, 64 CAL et 96 HELD ; les 3 nouvelles familles HELD totalisent 48 groupes indépendants. 153 paires de modèles logistique/Ridge, avant réserve ; refit DEV/CAL exactement identique à celui d'origine, gradient pénalisé par échantillon maximal logistique 1,392e−7, Ridge 2,16e−15. 19 584 prédictions CAL disponibles.

```bash
# Placer le monolithe V3.2.5 exact (SHA indiqué dans protocol.json) à côté du script, sous monolith.py.
sha256sum -c MANIFEST.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_s80c.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s80c.py replay --workers 2
```

L'audit indépendant ne réentraîne rien et recalcule les probabilités, le score de Brier, la régression, les seuils, les calibrants, les cibles énergétiques, les sept portes sur les données archivées. Le rejeu exige le monolithe. Les archives de simulation n'incluent aucune mesure humaine ni instrument réel.

## Résultats HELD — 0/7 portes

Le checkpoint effectif de 954 748 octets (SHA-256 `032b58f94c5170340df8f0e5e11ee8d2b258b97ea18c8c9b6f24a28104f8a908`) a été vérifié à l'octet près dans la sauvegarde privée avant l'ouverture de la réserve. Les sept empreintes FROZEN sont conformes. Le protocole et l'ajustement n'ont pas été modifiés.

96 groupes indépendants, 192 situations appariées : 48 groupes de familles nouvelles, 48 de familles connues mais paramètres et tirages nouveaux. 864 batteries uniques HELD, 2 088 au total (deux cas par groupe partagent la même batterie A) ; 153 paires de modèles, 29 376 probabilités HELD et 88 128 prévisions numériques. Ces nombres ne constituent pas des observations statistiques indépendantes.

| Représentation w=128 | Brier | Erreurs /192 | MSE H16 | MSE H64 | MSE H192 |
|---|---:|---:|---:|---:|---:|
| BASE riche | .097728 | 21 | .068832 | .078608 | .143329 |
| RAW +29 | .101063 | 23 | .070024 | .049433 | .088235 |
| SIGN | .102236 | 23 | .065555 | .048725 | .088540 |
| COND | .104190 | 23 | .061176 | .050630 | .095445 |
| CROSS | .107931 | 30 | .061934 | .050091 | .094712 |
| Placebo P11 | .100213 | 24 | .073974 | .053297 | .100618 |

Les prédictions de la réponse indépendante donnent quelques gains locaux, notamment +12,63% de réduction MSE COND/RAW à w128/H16, et gains descriptifs dans 6 des neuf orientations au total. Ces scores secondaires n'ont pas de porte confirmatoire ; ils ne restaurent pas les résultats binaires négatifs. Les gains de RAW sur BASE pour la cible continue sont eux aussi dépendants de l'orientation. Les modèles simple riche et RAW, construits sur exactement les mêmes acquisitions, constituent les comparateurs pertinents.

| Porte | Résultat |
|---|---|
| G1 COND vs RAW | gain Brier −.003127, IC [−.009345, .002498] |
| G2 CROSS vs RAW | −.006868, IC [−.013544, −.000055] |
| G3 COND vs placebo P11 | −.003977, IC [−.007727, −.000384] |
| G4 COND vs RAW familles nouvelles | −.007450, IC [−.016533, .000502] |
| G5 abstention | risque à 50% de couverture 2/96 → 1/96 ; gain .010417, IC [0,.03125] |
| G6 nul C7 | 16 rejets faux/96 (16,67%), Wilson supérieur .2537, couverture 100%, 53/96 changements rejetés |
| G7 C8 | sensibilité 3/18 (16,67%) et spécificité 78/78 (100%) |

Toutes les cinq p-valeurs Holm sont 1 ; aucune porte ne passe. Le test d'erreur au seuil 50% améliore d'une seule erreur et ne satisfait ni le gain minimum ni l'incertitude. De plus, le modèle de prédiction d'erreur n'a été ajusté que sur onze erreurs dans CAL. Le calibrant indépendant détecte mal les non-linéarités : une faible erreur de calibration ne certifie pas l'instrument. Le commentaire du protocole « toutes les six » est une description approximative ; le code gelé sélectionne effectivement 18 groupes clip sur 96. Aucune correction postérieure des groupes ou des critères.

**Conclusion :** la contradiction calibrée peut changer la représentation (donc le biais inductif), sans information nouvelle déterministe ; elle ne donne ici aucun avantage prédictif généralisé. En particulier C7 n'est pas calibré lors du transfert et C8 ne constitue pas une garantie d'observabilité. La théorie des désaccords doit conserver les contrastes signés comme descriptions et exiger une validation indépendante d'un gain à coût égal. Les 29 champs rangés par familles ne sont pas une preuve de classes physiques ; l'écart orienté et son inverse sont une seule coordonnée. Les rangs numériques des matrices de 29 écarts imputés par zéro sont 26,26,25 à w64,128,256 ; ils ne sont ni dimensions physiques ni estimateurs d'information. Tous les résultats de sous-familles, additions/retraits et orientations restent dans summary.json et predictions.json.

### Vérifications

Audit séparé : 138 252 contrôles, différence maximale 1,8874e−15, sept portes reproduites indépendamment. Rejeu natif : quatre groupes témoins recalculés à l'identique, ensemble des prédictions archivées et résumé strictement identiques. Aucune donnée humaine ni instrument réel. Les résultats ne démontrent pas H8 ni une référence 4 commune.
