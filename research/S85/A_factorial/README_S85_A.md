# S85-A — Trois non-linéarités, trois questions distinctes

## Périmètre et méthode

Factoriel 2×2×2, 96 groupes DEV, 128 CAL et 128 HELD indépendants, équilibrés. Les familles HELD 2–3 sont nouvelles par rapport à DEV/CAL 0–1. Intervention aléatoire commune connue; deux capteurs par horloge, redondants ou complémentaires, même coût de 128/256/384 valeurs selon le support. Les neuf orientations sont des transferts du diagnostic statique entre préfixes, pas des prévisions de transition future. Les 29 champs du vrai F3 via s57 V3.3.0 sont calculés; le backend natif n'est pas calculé dans ce banc. Base: résidus AR+commande et gain polynomial. Les classes/familles sont utilisées en ajout/retrait de champs, sans moyenne inter-ancres. C7 calibre les négatifs propres au facteur, autres facteurs mélangés; C8 représente disponibilité/masques, pas une observabilité garantie.

## Résultats primaires, méso→méso

| Acquisition | Cible | Brier simple | Brier +29/C8 | Gain | Erreurs simple/+29 (128) | FPR +29 | TPR +29 | Couverture +29 | Risque +29 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| red | Dynamique D | 0.20765 | 0.23567 | -13.49% | 40/42 | 0.00% | 9.38% | 27.34% | 28.57% |
| red | Réponse P | 0.31125 | 0.33313 | -7.03% | 51/52 | 1.56% | 6.25% | 67.97% | 40.23% |
| red | Capteur S | 0.06751 | 0.06853 | -1.50% | 10/14 | 4.69% | 96.88% | 82.03% | 2.86% |
| comp | Dynamique D | 0.20369 | 0.24078 | -18.21% | 47/45 | 0.00% | 26.56% | 52.34% | 20.90% |
| comp | Réponse P | 0.28273 | 0.30658 | -8.44% | 47/51 | 6.25% | 21.88% | 67.97% | 34.48% |
| comp | Capteur S | 0.05690 | 0.02942 | 48.29% | 7/3 | 0.00% | 96.88% | 82.81% | 0.00% |

### Acquisition à coût égal

| Cible | Gain complément/redondant simple | Gain complément/redondant +29 |
|---|---:|---:|
| Dynamique D | 1.91% | -2.17% |
| Réponse P | 9.16% | 7.97% |
| Capteur S | 15.72% | 57.06% |

**15/33 portes primaires** (5 par facteur et acquisition, plus trois duels +29). Aucune adoption générale si un seul critère échoue. La comparaison simple est descriptive complémentaire.

## Neuf orientations (gain Brier +29 contre simple)

| Apprentissage → test | Red D/P/S | Comp D/P/S |
|---|---|---|
| micro → micro | -23.8% / -16.6% / 12.0% | -44.6% / -12.3% / 23.2% |
| micro → meso | -43.3% / -10.8% / 50.8% | -21.4% / -15.1% / 38.8% |
| micro → macro | -47.3% / -6.4% / 40.7% | -19.2% / -6.3% / 2.5% |
| meso → micro | -33.0% / -22.7% / -127.3% | -29.7% / -17.4% / -26.1% |
| meso → meso | -13.5% / -7.0% / -1.5% | -18.2% / -8.4% / 48.3% |
| meso → macro | -16.4% / 0.6% / 30.6% | -30.0% / 2.1% / 64.1% |
| macro → micro | -20.8% / -27.9% / -156.3% | -24.6% / -41.9% / -153.1% |
| macro → meso | -23.5% / -14.6% / -0.7% | -22.1% / -29.1% / 9.4% |
| macro → macro | -5.0% / -1.8% / 64.2% | -10.8% / -4.0% / 58.5% |

## Familles et ablations, observations exploratoires

Ajouts donnant un Brier strictement inférieur à la base et retraits donnant un Brier inférieur à tous les champs, à méso→méso. Aucun choix de famille n'est recommandé en fonction de la réserve.

| Mode | Facteur | Famille | Ajouts meilleurs/base | Retraits meilleurs/+29 |
|---|---|---|---:|---:|
| red | Dynamique D | H4 | 1/4 | 3/4 |
| red | Dynamique D | H8 | 2/8 | 3/8 |
| red | Dynamique D | typed | 6/23 | 15/23 |
| red | Dynamique D | individual | 10/29 | 19/29 |
| red | Réponse P | H4 | 0/4 | 3/4 |
| red | Réponse P | H8 | 1/8 | 3/8 |
| red | Réponse P | typed | 10/23 | 15/23 |
| red | Réponse P | individual | 15/29 | 19/29 |
| red | Capteur S | H4 | 3/4 | 2/4 |
| red | Capteur S | H8 | 3/8 | 3/8 |
| red | Capteur S | typed | 18/23 | 12/23 |
| red | Capteur S | individual | 20/29 | 16/29 |
| comp | Dynamique D | H4 | 1/4 | 3/4 |
| comp | Dynamique D | H8 | 2/8 | 3/8 |
| comp | Dynamique D | typed | 12/23 | 12/23 |
| comp | Dynamique D | individual | 17/29 | 14/29 |
| comp | Réponse P | H4 | 0/4 | 2/4 |
| comp | Réponse P | H8 | 1/8 | 2/8 |
| comp | Réponse P | typed | 11/23 | 12/23 |
| comp | Réponse P | individual | 15/29 | 16/29 |
| comp | Capteur S | H4 | 4/4 | 0/4 |
| comp | Capteur S | H8 | 4/8 | 0/8 |
| comp | Capteur S | typed | 17/23 | 5/23 |
| comp | Capteur S | individual | 20/29 | 7/29 |

## Alias exact et identifiabilité

Une même série y=h(x)=x+x³ est observée dans deux mondes à dynamique latente et capteur différents. Les données redondantes et leurs 29 champs sont identiques aux trois supports. La seconde mesure directe de l'état physiquement défini diffère, RMS **0.05926195**, avec **384** mesures par monde. La réponse peut changer en même temps sous changement de coordonnée; cet alias ne démontre donc pas qu'un facteur change seul. L'observation directe doit correspondre à une définition indépendante de l'état. Aucun algorithme sur y et sa copie bruitée ne peut lever l'alias exact; des capteurs réellement complémentaires peuvent le faire.

## Limites et interprétation

Les étiquettes D/P/S sont les mécanismes générateurs, non des classes physiques universelles. Un capteur non linéaire peut produire une signature apparente de non-linéarité sans dynamique non linéaire; un régime critique ou chaotique exige des observables dynamiques indépendantes. Aucune validation de H8 ou de la référence 4. Les nouvelles fonctions, taille d'échantillon, bruit et choix du modèle limitent le transfert. Les seuils C7 transportés ne garantissent pas leur niveau d'erreur, notamment sous nouvelle famille. L'abstention comporte deux seuils (.2 et seuil positif CAL), non un intervalle de confiance physique. Tous résultats de familles exploratoires, aucun réajustement HELD.

## Rejouabilité

Monolithe V3.3.0 SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3 inchangé. La commande python run.py held vérifie le pré-gel et calcule la réserve; python run.py replay reproduit les scores et l'alias; python audit.py vérifie indépendamment les scores, seuils et huit groupes recalculés. Le moteur exact doit être placé dans ../shared/ selon le nom indiqué dans run.py. Python/NumPy/scikit-learn requis. Données entièrement synthétiques. Les 29 valeurs, statuts et masques sources sont conservés.
