# Contre-audit indépendant S133-E : biais de bande spectrale
Audit indépendant du théorème, du code, de la grille, des agrégats et du périmètre. Aucune modification des originaux ni du monolithe.
## Théorème
Pour T>0, h>0 et une mesure positive spectrale fixe, avec q réel fini, le noyau spectral de rapport de bandes temporelles est R(x)=∫_[2T,4T]t^q exp(-xt)dt / ∫_[T,2T]t^q exp(-xt)dt. Sa dérivée logarithmique est E_den(t)-E_num(t)<0, parce que les supports sont ordonnés, avec recouvrement seulement d'un point nul sous densité positive. La moyenne pondérée de R(x) sur [l,u] est donc décroissante quand l augmente (on retire les plus grands termes) ou u augmente (on ajoute les plus petits). Une coupure aux hautes fréquences pousse le rapport vers le haut ; une coupure aux basses fréquences le pousse vers le bas.
La substitution t=2v dans le numérateur montre R(x)=2^(q+1)E_den(exp(-xv)), v∈[T,2T]. Pour 0≤l<u fini, on a q+1-2uT/ln2≤log₂(B(2T)/B(T))≤q+1-lT/ln2. La bande complète à densité x^(h-1) donne P=Γ(h)t^(-h) et B=T^(q+1-h)Γ(h)∫_1^2 v^(q-h)dv ; la pente est q+1-h. Pour h=q+1, B=Γ(h)ln2. Avec h=D/a uniquement sous dispersion/mesure homogène déclarée et poids spatial non modifiant l'exposant, R=a(q+1) est donc une référence d'observable de retour ; elle n'est pas automatiquement une référence RG ni la référence universelle quatre. Pour une référence généralisée R et D dimension spatiale déclarée, le signe de (D−R)ln b (b>1) est opposé à q+1−h. La coupure l>0 impose une convergence à **long temps**, non nécessairement au voisinage de t=0 si u=∞. Une bande instrumentale ne démontre pas une coupure physique. 
Le code gamma/incomplete gamma respecte ces identités et emploie différences de queue stables. Le compteur publié 28 320 est un compteur de contrôles du programme (il incrémente 4 par ligne malgré une borne inférieure conditionnelle, et les contrôles composites), non un décompte littéral des instructions assert ; sans conséquence sur les valeurs calculées. Les « signes opposés stricts » sont ceux au-delà du seuil de diagnostic ±.02 déclaré, pas un taux d'erreur probabiliste.
## Recalcul indépendant intégral
Aucune fonction du calcul source importée. Avec z=Tx, w=z^h et v=t/T :
B=T^(q+1−h)/h∫_(Tl)^h^(Tu)^h dw ∫_1^2 v^q exp(-v w^(1/h))dv.
Quadrature adaptative en w, découpée à des z déterministes pour les queues, quadrature Legendre 64 points sur v. Ni gamma incomplète ni import du code calculant la grille. Recalcul des 10 080 bandes des 5 040 lignes (5 600 intégrales distinctes après cache), rapport/pente de chaque ligne et agrégats ; 49 666 assertions, max erreur relative des bandes 1.80e−10, max écart de pente 2.59e−10, max erreur du cas complet 2.22e−16. Les 7 812 variations monotones, bornes et toutes les catégories signées sont reproduites:
- Sans coupure 252/252 concordants.
- Hautes fréquences retranchées 108 oppositions, 60 marginalités masquées, 3 faux zéros.
- Basses fréquences retranchées 55, 57, 3.
- Deux coupures 539, 358, 21.
Au total 702 oppositions, 475 masquages et 27 faux zéros, 3 836 concordants. Ces résultats décrivent une grille déterministe, pas une population. Contrôle du manifeste 8/8, protocole conforme, deux fichiers du rejeu source identiques. Rejeu indépendant exact.
## Données physiques
Le rapport E présente une source prospective de DLS/NSE/SANS, sans téléchargement réussi ni réanalyse physique. Cet audit ne récupère aucune donnée ni ne prétend vérifier indépendamment l'état du serveur ou la source bibliographique citée. Le no-go pour validation de retour conjoint est correctement indiqué. Un corrélateur collectif n'est pas une probabilité de retour local, les acquisitions distinctes doivent être métrologiquement qualifiées. Aucun résultat physique ni référence 4 universelle n'est établi.
Reproduction :
```sh
OPENBLAS_NUM_THREADS=1 python audit_E.py --E chemin/E --replay chemin/E_replay --out review_results.json
```
