# S86-E — Atlas exact 1D–10D : ce que la carte peut et ne peut pas identifier

**Témoin analytique, non validation empirique.** Moteur et texte originaux inchangés. Calcul indépendant en rationnels, unités de ln(2). Les valeurs D incluent 1 à 10 et 3,5 / 3,75 / 4,25 / 4,5 : elles sont des paramètres mathématiques, pas les sorties d'estimateurs. Les trois horizons stylisés ont des rapports d'échelle 2, 4 et 16 ; il n'est pas supposé qu'ils représentent une durée physique ou une cadence.

La carte de 420 cellules représente T(D,r,n)=(D−r) ln(n). Les teintes correspondent seulement à la tension relative au r choisi, jamais à un verdict de confinement, de transition ou de chaos. La diagonale zéro n'est pas une preuve du rôle de 4. Pour tout n>1, le signe dépend de D−r, et le passage de n à 2n décale exactement T de (D−r) ln(2). Ceci ne suppose aucune dynamique d'un instrument estimant D.

## Trois résultats exacts

1. **Contrastes entre dimensions.** T(D₁,r,n)−T(D₂,r,n)=(D₁−D₂)ln(n) ; la référence disparaît. Les différences entre colonnes de référence sont indépendantes de D. À n fixe la matrice centrée par colonnes est de rang au plus un ; la matrice brute est de rang au plus deux. Pour n variable, les colonnes T_r restent dans l'espace engendré par D ln(n) et ln(n). Ainsi, ajouter dix colonnes de référence à un modèle qui dispose déjà des deux termes ne crée aucune information indépendante.
2. **Calibration non identifiable sans ancrage.** Dans y=c(D−4)ln(n)+b ln(n), le remplacement de 4 par n'importe quel r et de b par b+c(r−4) donne exactement le même y. Un ajustement avec une intercept d'échelle libre ne peut départager les références. Une observable indépendante ou une contrainte physique identifiée est indispensable.
3. **Trajectoires non linéaires.** Sur quatre intervalles logarithmiques égaux, D constant 4, D=(2,6,6,2), D=(6,2,2,6), et D=(1,3,5,7) donnent tous le même zéro intégral final autour de r=4, mais leurs trajectoires locales sont différentes. Un zéro global ne prouve ni criticité, ni absence de transition. Préserver les chemins, les supports et les incertitudes, pas seulement le score cumulé.

Ces propriétés sont vérifiées au moyen de 119 705 assertions rationnelles dans `atlas_exact.py`. `plot_atlas.py` génère les deux cartes dérivées (pas de nouvelle donnée ni nouvelle preuve physique). Les couleurs des projections ne classent pas des régimes. Les axes de C1–C6 doivent être évalués indépendamment, C7/C8 qualifier hypothèses et observabilité.

## Rejeu

Dans un dossier contenant les fichiers extraits :

```
python atlas_exact.py
python plot_atlas.py  # numpy et matplotlib, facultatif pour les calculs exacts
```

Le CSV et le JSON constituent les sorties numériques exactes ; le PNG dépend du moteur graphique. Voir le manifeste pour l'intégrité des fichiers archivés.
