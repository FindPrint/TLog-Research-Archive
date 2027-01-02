# S131-F — Même spectre de retour, dimensions différentes

## Résultat exact et limites

Soient des taux positifs (r_j) et des masses spectrales positives (W_j). Le retour
(P(t)=\sum_j W_j e^{-r_jt}) et ses moments régularisés
(M_q(\lambda)=q!\sum_j W_j/(\lambda+r_j)^{q+1}) dépendent exclusivement de ce spectre de taux. Dans le modèle de grille annoncé, (r_j=k_j^a) et (W_j=k_j^{D+\beta}=r_j^{\nu}), où (\nu=(D+\beta)/a). La normalisation de bande est déclarée et les supports en taux coïncident ; les supports en k ne sont pas supposés connus de l'observateur. Par conséquent, pour chaque ν, le retour entier est identique (tous t, pas seulement les 25 moments testés), quelles que soient les représentations compatibles de D,a,β.

Les 120 représentations donnent exactement trois signatures, 40 par ν. Avec tous les moments seuls, aucune identification unique. L'information indépendante de a réduit à 10 et celle de D à 4. β seul identifie 26/120 dans ce catalogue fini, mais pas généralement. Deux mesures portant sur **deux paramètres distincts** identifient la troisième dans les 120/120 cas, conditionnellement à la famille et à la normalisation déclarées. Une somme D+β seule n'est pas la paire de mesures D et β.

Exemple ν=2, q=1 : (a,D,β)=(1,1,1), (2,4,0), (3,6,0), (6,10,2). Les quatre retours sont identiques mais les références conditionnelles sont respectivement 1,4,6,10. L'excitation peut être négativement pondérée dans d'autres cas du catalogue ; aucune loi sur β n'est présumée hors de ce modèle. Une mesure spatiale absolue, une dispersion ou une excitation indépendante peut lever cet alias. Les 25 moments ne sont pas 25 mesures physiquement indépendantes.

Sur 600 comparaisons, le signe de D−4 est opposé au signe de D−R_q dans 252 cas ; 156 cas ont un seul signe nul, 192 coïncident. Ces comptes sont structurels, pas des fréquences physiques estimées. La formule R_q concerne la frontière asymptotique d'une famille de transport, pas une divergence réelle à bande finie. Le contre-exemple respecte la formule TLog originale mais interdit de déduire universellement D ou R de la seule dynamique de retour.

Rejouer : `python run.py` ; résultat JSON exact. 9 180 assertions, arithmétique rationnelle. Le protocole a été fixé avant le calcul. Aucune donnée individuelle, aucun monolithe modifié.
