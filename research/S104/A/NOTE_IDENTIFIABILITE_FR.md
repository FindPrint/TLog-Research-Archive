# Témoin exact S104-A : alias latent / acquisition

Soit un même signal latent \(x_t\) et un gain \(g>1\), appliqué après une intervention datée. Dans le sous-banc AR1 :

- bras P : l'amplitude du système devient \(x'_t=gx_t\), et le capteur primaire fidèle observe \(gx_t\) ;
- bras I : le système latent ne change pas, mais le gain du capteur primaire devient \(g\), et il observe également \(gx_t\).

Les observations primaires complètes sont exactement identiques dans ces deux bras appariés ; les 29 champs, les fenêtres causales de toute taille, les différences signées et toute image déterministe dérivée de ces mêmes observations ne peuvent donc les distinguer. Cela ne dit pas que leur dynamique réelle est identique. Une observation indépendante qui mesure \(x'_t\) dans P et \(x_t\) dans I rompt l'alias sous les hypothèses déclarées d'instrumentation.

**Borne exacte pour toute prédiction déterministe utilisant seulement le capteur primaire.** Si \(p\in[0,1]\) est la prédiction commune des deux bras, les labels physiques sont respectivement 1 et 0. Leur somme de pertes Brier vaut
\[
 (1-p)^2+p^2=2(p-1/2)^2+1/2\ge 1/2.
\]
La moyenne Brier des deux bras est donc au moins 1/4 ; sur les trois bras N/P/I, même une prédiction parfaite du bras N ne peut abaisser la moyenne sous 1/6 pour cette famille. À seuil déterministe, il y a au moins une erreur sur trois décisions. Ce résultat n'est pas une nouvelle propriété démontrée de TLog ni une loi universelle de la physique : c'est une limite d'information conditionnelle dans ce témoin.

## Qualification du rang C7

Soit \(M_j\) le maximum des scores des deux bras non physiques N et I pour le monde indépendant j de CAL, après gel des statistiques DEV. Pour un score \(s\) réservé, le rang \(p=(1+\#\{M_j\ge s\})/(59+1)\) est discret. Sous échangeabilité des mondes et de leurs deux bras non physiques, le maximum réservé a un rang super-uniforme (avec conservatisme en cas d'égalité). L'alerte d'au moins un bras N/I est donc contrôlée marginalement au niveau préfixé 0,05 pour ce générateur. Ni les champs non qualifiés ni les changements du modèle d'acquisition non représentés dans CAL ne sont couverts. Cette garantie ne fournit aucun mécanisme physique et ne détermine aucune référence dimensionnelle.

Le rang numérique C7 est construit dans le banc expérimental ; ce n'est pas une calibration universelle ajoutée au monolithe. Les champs catégoriels et les statuts restent explicites afin de ne pas transformer une catégorie spectrale ou une donnée absente en distance physique.
