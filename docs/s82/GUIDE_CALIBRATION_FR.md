# Comprendre la calibration dimensionnelle : guide pratique S82

**Aucun nouveau calibrateur physique n'est adopté.** Cet exemple renvoie aux bancs expérimentaux séparés. Le moteur actif V3.2.5 et la candidate logicielle V3.2.7 gardent leurs calculs actuels. [Guide de prise en main S81](../s81/PRISE_EN_MAIN.md) et [monolithes](../MONOLITHES.md).

## Les cinq sorties à ne pas confondre

| Symbole | Sens | Exemple/condition |
|---|---|---|
| D | Dimension spatiale physique déclarée ou étalon externe | Un milieu terrestre tridimensionnel : D=3, même si une sonde ne voit qu'une ligne |
| d_j | Estimand géométrique, temporel, spectral ou autre de l'estimateur j | Conserver unités, incertitude, support et qualification; une entropie n'est pas une dimension |
| d_c | Référence critique du modèle de flot | Ajustable seulement dans une famille et si les étalons sont identifiants; 4 reste l'hypothèse originale |
| b=L/L0 | Rapport physique d'échelles déclaré | longueur, nombre d'onde avec orientation inverse, ou autre axe doté d'un sens physique; distinct de n, w et cadence |
| u | Couplage positif mesuré indépendamment | Il ne doit pas être construit à partir de T_log ou d_j pour ensuite prétendre expliquer d_j |

## Procédure conceptuelle à tester (pas une commande existante du moteur)

- Déclarer les axes, unités, interaction, supports, budget de mesure et étalons. C8 vérifie la résolution, continuité et possibilité d'identifier la quantité; déclarer ne démontre pas la validité du mécanisme.
- Préserver les 29 résultats bruts, les familles comparables, C1 à C6 et les couches C7 (nuls) C8 (observabilité). Ne jamais moyenner les ancres hétérogènes pour construire une dimension.
- Calibrer sur DEV uniquement. L'hypothèse de flot scalaire donne, pour \(\ell=\ln b\), \(dT_{obs}/d\ell=c(D-d_c)+au\); donc \(D_{dyn}=d_c+(dT_{obs}/d\ell-au)/c\). L'équation intégrée ne demande pas une dérivée brute des données bruitées. Si le modèle ne suffit pas, comparer explicitement des interactions concurrentes et garder les résultats non estimables.
- Comparer d_j et D_dyn sur des étalons indépendants et dans neuf orientations court/moyen/long terme. Utiliser séparément les horizons temporels et les bandes d'échelle. Une courbe, une carte de récurrence ou un spectrogramme dérivés des mêmes données ne constituent pas une mesure physique nouvelle.
- C7 teste les modèles nuls adaptés; utiliser des réserves distinctes et couvrir les biais cachés. Une bonne prévision du couplage ne certifie pas la référence ni la nature de l'interaction.
- Rapporter conjointement le T_log original (d_j−4)ln n, les tensions conditionnelles expérimentales, l'incertitude et les contradictions, avec les axes et conditions. En cas de rang insuffisant ou d'erreur de transfert trop grande, renvoyer NON_IDENTIFIABLE ou NON_ESTIMABLE, pas une valeur 4 de secours.

## Rejouer ce qui est réellement disponible

[Rapport scientifique S82](../../research/S82/README_S82.md) et [archives complètes](../../research/S82/ASSETS.md). Télécharger chaque ZIP et exécuter son script dans un dossier isolé; les archives ne sont pas des dépendances du moteur. Les figures sont calculées à partir des observations (synthétiques ou instrumentales selon le banc), non inventées. L'archive publique ne contient pas les fichiers bruts de Wellington; le protocole explique leur récupération épinglée. Aucun changement du moteur, aucune adoption du flot physique, aucune nouvelle loi universelle.
