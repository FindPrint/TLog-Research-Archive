# S34-P — Isoler le plafonnement à Phoenix sans modifier le moteur
Banc rétrospectif S33, réserve connue. Source et 98 fenêtres inchangées. Tous les 95 modèles historiques ont été rejoués en inférence à partir des coefficients gelés et reproduisent exactement prédictions et acceptations. Deux modèles robustes clip8 réajustés reproduisent exactement coefficients et seuils. 14 ajustements de représentations et 44 politiques scorées incluant deux gardes de chaque variante et deux historiques; seuil médiane calibration, même décodeur, même normalisation/support, mêmes indicateurs, même budget. Les 24 fenêtres de quatre villes de réserve coloc. n'offrent qu'un cas >5 (seuil illustratif). Ne pas présenter une différence rétrospective comme nouvelle validation.
| Variante | MAE de prédiction d'erreur | MAE prédite Phoenix | Acceptations/24 | Mauvaises à 12 décisions |
|---|---:|---:|---:|---:|
| Simple historique |1,541096|21,973057|9|0|
| Complet historique |2,305009|0|11|1|
| Simple robuste clip8 |1,895399|2,608200|12|0|
| Simple robuste brut |1,776310|28,427632|12|0|
| Simple robuste signlog |1,979456|2,773340|12|0|
| Simple robuste overflow |1,891627|2,755778|12|0|
| Simple robuste clip32 |1,535138|11,647095|12|0|
| Complet robuste clip8 |2,175008|1,262899|8|1|
| Complet robuste brut |1,888573|8,034264|7|0|
| Complet robuste signlog |2,193379|1,226409|8|1|
| Complet robuste overflow |2,171994|1,414571|8|1|
| Complet robuste clip32 |2,008003|5,167942|7|0|

## Contrefactuel exact de calcul
MAE observée Phoenix = 17,143307989. À coefficients clip8 constants, remplacer le seul vecteur de valeurs plafonnées par z non plafonné tout en conservant identiques indicateurs et poids fait passer la prédiction **simple robuste 2,6082 → 46,1314** et **complète robuste 1,2629 → 9,5793**. En réajustant sur train non écrêté sans retoucher la réserve : 28,4276 simple et 8,0343 complet. C'est l'effet numérique du clipping, pas une attribution causale du défaut instrumental. Le plafonnement seul n'explique pas tout; aucun ajustement ne démontre amélioration indépendante.
L'étendue des sorties du décodeur (simple_19) est 284,817 à Phoenix, z=58,515; dans le train, maximum 60,697 et 2 dépassements seuil8. Le déplafonnement de ce seul champ donne +1,48639 au log(1+erreur prédite) simple, donc 14,9522 au lieu de 2,6082; modèle complet +0,50008, soit 2,7312 au lieu de 1,2629. Les autres champs peuvent augmenter ou diminuer le score. Les champs dont aucun dépassement n'existe en formation ont un coefficient d'overflow additionnel nul. Conserver un canal d'information n'assure pas qu'un modèle puisse l'exploiter hors domaine.
La garde stricte tout-OOD et la garde fraction par blocs n'améliorent pas les acceptations dans les deux modèles complets clip8/brut: 8 et 7 choix respectivement, tous déjà sans OOD dans les fenêtres acceptées; pas de gain opérationnel. Le seul cas extrême reste trop peu informatif pour estimer le risque; n=4 villes réellement réservées au niveau groupe. Les 22 fenêtres voisines non coloc. demeurent descriptives. Le petit avantage rétrospectif simple clip32 ne sert pas à la sélection des paramètres sur une future réserve.
## Reproduction
Protocole et script gelés avant ces variantes mais après la campagne S33 connue. Verrous identiques même en empoisonnant y hors train. Quatre sorties JSON de diagnostic rejouées à l'octet près. Le cas Phoenix était connu; aucun gain attaché au monolithe et aucune adoption. 
