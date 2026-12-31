# S103-D — Les images apportent-elles une information prédictive?
**Conclusion : visualisation utile pour l'audit humain, aucun gain prédictif spécifique aux pixels confirmé.** Le code V3.4.4 reste intact. Ce banc compare une représentation visuelle des mêmes mesures, pas un nouveau capteur, une photographie physique ou un modèle de vision préentraîné.

## Protocole
64 mondes indépendants (20 DEV, 20 CAL, 24 HELD), 128 états, chacun sous 3 conditions instrumentales (propre, lacune déclarée, défaut caché). Trois rôles (cible, contrôle, flux), axe temporel déclaré, et horizons 96/192/384 points. Budgets planifiés identiques; une lacune diminue volontairement les observations utilisables. Les familles HELD diffèrent des familles DEV/CAL. Chaque observation produit 29 résultats typés par rôle/horizon, soit 100 224 entrées sur 384 observations; les résultats partagés des rôles inchangés sont réutilisés, non recalculés. Les catégories, refus et hors-support sont conservés. Les images ne proviennent pas d'une nouvelle acquisition. 384 PNG RGB 58×153 encodent les 261 tuiles par observation (ligne = estimateur, colonne = rôle/horizon). Les rangs C7 ne sont pas calculés pour chaque pixel; les permutations appariées par monde testent exclusivement les comparaisons primaires de modèles. Calibration des amplitudes DEV seule, tous les variants; pas de moyenne de dimensions.

Les couleurs de statut et barres signées sont entièrement décodables en niveaux quantifiés; QUANT contient exactement ces codes. M29 conserve les amplitudes continues normalisées. SIGN conserve aussi différences intra-ancre entre horizons, signes avec garde ULP et produits inter-rôles. PIXEL = raster aplati (pas de CNN). VIZ = codes plus différences de voisinage. Les comparateurs comprennent des pixels permutés, des masques effacés et une image blanche. Un changement d'ordre peut changer un modèle fini (surtout arbres) sans changer le contenu informationnel.

## Résultats principaux HELD propre
Brier plus faible = meilleur; 48 observations (24 mondes appariés).

| Représentation | Régression logistique | ExtraTrees |
| --- | ---: | ---: |
| BASE | .26635 | .21379 |
| +29 | .24973 | .22377 |
| SIGN | **.21866** | **.20801** |
| QUANT | .24906 | .22291 |
| PIXEL | .24914 | .21918 |
| VIZ | .23947 | .21981 |
| PIXEL_SHUFFLE | .24914 | .21628 |
| PIXEL_NOMASK | .24905 | .20606 |
| PIXEL_BLANK | .26635 | .22691 |

0/4 portes primaires réussies: PIXEL et VIZ n'atteignent jamais l'amélioration relative préfixée 5% vs +29; meilleur gain visuel 4,1% (VIZ LR, p Holm .377). SIGN surpasse les deux alternatives visuelles principales PIXEL et VIZ; le retrait exploratoire des masques améliore localement ET (mais pas LR) et ne constitue ni confirmation ni permission de supprimer les masques de qualification. La réorganisation des mêmes pixels change la prédiction ET, tandis que l'écart maximal LR est de 1,24e−10. L'image blanche donne la même sortie LR à l'arrondi près, mais change ET en raison de son tirage de caractéristiques, même sans information supplémentaire. Ces contrôles étayent une sensibilité à la représentation et au modèle, pas une nouvelle propriété physique.

## Qualification instrumentale séparée du régime
Les pertes déclarées détectées 48/48 par tous les modèles; cela ne démontre pas un avantage visuel, puisque le statut C8 et le témoin brut signalent déjà le manque. Pour les défauts cachés, PIXEL détecte 1/48 (LR), 12/48 (ET), VIZ 12/48 et 11/48, sans faux monde positif observé (0/24). Le seuil figé CAL est strictement supérieur au maximum des 20 mondes propres; sa maîtrise en transfert de mécanisme n'est pas garantie. M29 détecte 9/48 et 14/48, avec 0 et 1 faux monde; le comparateur BASE ET détecte 13/48 mais déclenche sur 12/24 mondes propres. L'abstention VIZ LR garde 84/96 observations et produit risque .26190 contre .26042 sans abstention; PIXEL ET garde 84/96, risque .28571 contre .30208. Pas de confirmation indépendante d'un gain robuste du risque. Tous les faux positifs, défauts cachés et pertes sont rapportés dans RESULTS.json.

## Vérification et portée
463 contrôles du banc, 522 247 assertions d'audit indépendant (structure, appariement, 384 PNG, décodage), monde 0 de chaque partition rejoué exactement. Rejeu complet des prédictions, scores, bornes DEV, hashes images et exemple byte-identique. Le nombre d'assertions logicielles ne constitue pas un effectif expérimental. Les 64 mondes restent seuls groupes indépendants. Aucun résultat clinique/causal ni preuve de référence 4. Aucune recommandation d'augmenter le monolithe d'un moteur d'images à ce stade. Recommander une sortie graphique facultative, fidèle aux mesures et aux refus, et de garder les profils signés comme piste scientifique à tester.

FIGURE_HUMAINE.png : figure annotée du premier monde HELD, état 0, choisi par index; uniquement pour lecture humaine et jamais injectée dans le modèle. Les PNG individuels sans annotation sont fournis (images/DEV, CAL, HELD).

## Reproduction
Monolithe source SHA-256 332ae48463ea33b8f9a7f036d41de658d777b610e2205741fb7743209c29568c, au chemin ../../s102/A/TLog_V3_4_4_Universel_Candidate.py. Runtime Python, NumPy, sklearn, Pillow dans ENVIRONMENT.json. Les générateurs n'utilisent aucune donnée individuelle ou externe.
```sh
sha256sum -c PRE_EXECUTION.sha256
sha256sum -c ANALYSIS_FREEZE.sha256
python generate.py DEV --workers 2
python generate.py CAL --workers 2
python generate.py HELD --workers 2
sha256sum -c DATA_FREEZE.sha256
python infer.py
sha256sum -c FIRST.sha256
python audit.py
python illustrate.py
```
