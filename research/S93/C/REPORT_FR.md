# S93-C — Trois nouvelles significations candidates de w

## Verdict
**Ne pas introduire automatiquement w dans T_log.** Trois quantités adimensionnelles ont bien été mesurées et sont utiles pour décrire l'observation. Aucune n'améliore le score selon le critère expérimental prévu. Elles ne sont ni des lois physiques nouvelles, ni des substituts à la dimension, ni des poids universels. Elles doivent rester séparées dans le contrat C8, avec des statuts de disponibilité et le nom de l'estimateur concerné. Les seuils d'abstention doivent être validés pour le sens de la mesure, pas forcés à partir d'une qualité générique.

| Candidat | Définition | Interprétation limitée |
|---|---|---|
| w_info | n_eff/n_obs | Support effectif pour une moyenne et un modèle de dépendance déclaré |
| w_cov | n_obs/N_planifié | Couverture de la grille physique déclarée ; continuité distincte |
| w_rank | (tr R)^2/(p tr(R²)) | Diversité de covariance des p flux ; dépend de la représentation |

Ces mesures sont sans étiquette et sans paramètre libre ajusté par domaine; cela ne les rend toutefois pas universelles. Dans la formule, remplacer n par n_eff revient à ajouter exactement (d-4)ln(w_info). Ce n'est pas équivalent à multiplier par w_info. Dès que n, n_eff >1 et w>0, les deux extensions conservent le signe de d−4. À n_eff=1 le logarithme s'annule et la lecture devient non discriminante. La référence 4 est intacte et n'est pas confirmée. Un w qui varie selon échelle ou flux peut changer le classement entre observations, mais ne peut, à lui seul et à d fixé, révéler un autre point critique.

## Expérience
Monolithe V3.4.0 gelé SHA-256 e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e. F3 Levina–Bickel sur nuage de points, Theiler=0 (lecture géométrique, pas temporelle); les 29 champs F3 sont calculés séparément sur la première série scalaire de chaque vue (aucune moyenne entre classes, aucun usage des valeurs individuelles comme D physique). Vérité D=2/3/5/6 d'une projection linéaire de gaussiennes. 32 mondes DEV, 32 CAL et 64 HELD, chacun 5 vues appariées, 640 batteries au total = 18 560 entrées. Réserve HELD indépendante des graines de DEV/CAL, même familles génératrices, stress renforcés. Protocole, code et données DEV/CAL gelés localement avant HELD, pas de préenregistrement public/privé distant. Aucun réglage après HELD. Simulation expérimentale, pas certification confirmatoire de domaine.

Les modèles logistiques univariés sont ajustés DEV uniquement, avec même règle de standardisation et même régularisation. Brier sur le support commun 192/320 vues HELD (les répétitions exactes ont fait refuser d et les lacunes empêchent de calculer l'ESS temporel). L'IC95 apparié utilise 2 000 rééchantillonnages des 64 mondes, pas des mesures supposées indépendantes.

| Score | Brier | Gain contre T original [IC95] | Couverture brute |
|---|---:|---:|---:|
| T original | .132388 | — | 80% |
| T × w_cov | .137687 | -.005299 [-.007364 ; -.003297] | 80% |
| T(n_eff,d) | .145119 | -.012731 [-.018133 ; -.006859] | 60% |
| T × w_info | .213636 | -.081248 [-.093018 ; -.067545] | 60% |
| T × w_rank | .128252 | +.004136 [-.002797 ; +.011975] | 80% |

**0/4** passent le critère de gain Brier ≥ .01 et IC95 strictement positif. 0 changement de signe des variantes sur support disponible. Même résultat avec n réduit par des lacunes si d est identique : le signe ne dépend pas de la quantité de données au-delà de n>1.

## Qualification séparée
Seuils de qualité déterminés sur CAL pour viser 70% de couverture; refus explicités; comparaison à la confiance |T| à nombre de décisions HELD égal (ce dernier tri est descriptif, pas un seuil opérationnel transféré).

| Critère de retenue | Couverture HELD | Erreur signe | Erreur référence au même nombre |
|---|---:|---:|---:|
| valeur absolue de T | 69.38% | 14.86% | 14.86% |
| w_cov | 60.00% | 23.96% | 16.15% |
| w_info | 51.88% | 24.70% | 13.25% |
| w_rank | 64.69% | 19.32% | 15.46% |
| min des 3 qualités | 51.88% | 24.70% | 13.25% |

0/4 critères de réduction d'erreur ≥5 points, couverture≥60%, IC positif. L'abstention générique ne suffit pas. Le rang moyen par monde est corrélé positivement avec l'erreur de signe (Spearman .772, rang empirique p=.001 sur 999 permutations de mondes). Il est aussi lié à la dimension elle-même : cette association ne démontre ni une causalité ni une qualité de mesure, et illustre la nécessité de conditionner le nul sur l'estimand et sa géométrie.

| Vue (64 mondes chacune) | MAE d | Erreurs de signe parmi estimables | n_eff médian | w_rank médian |
|---|---:|---:|---:|---:|
| IID | .22356 | 0/64 | 160.00 | .6231 |
| AR(1) rho=.85 | .80876 | 14/64 | 16.26 | .5525 |
| Répétition ×4 | non estimable | 64/64 refusés | 38.29 | .5806 |
| Lacunes 35% | .30502 | 0/64 | non estimable | .6182 |
| Copies affines des canaux | 1.34176 | 32/64 | 160.00 | .2938 |

Dans l'AR(1), le nombre effectif oracle de la moyenne est 13.489, non celui de Levina–Bickel ou de Higuchi. La répétition exacte conserve une couverture de 1 et beaucoup de signal apparent, mais ne constitue pas 160 observations indépendantes ; le nuage contient seulement 40 états distincts. Une couverture élevée n'est donc pas une preuve d'informativité. Les copies affines trompent aussi w_info, qui mesure la dépendance temporelle sur un seul canal. Les lacunes font refuser tous les 29 estimateurs temporels (1 856/1 856 champs), à juste titre selon le contrat de continuité ; le nuage de points possède ici un autre estimand géométrique dont le calcul sur les points disponibles est explicitement admissible. Il est injustifié de faire refuser indistinctement toute lecture de données incomplètes.

## Contre-exemples et conséquences pour TLog
- Deux mondes de D=3 et D=6 peuvent produire exactement les mêmes 160×6 observations si trois dimensions restent cachées : mêmes d et w_rank, toutes les fonctions déterministes des observations indiscernables. Seule une acquisition indépendante peut lever cet alias.
- Mélange linéaire inversible de 3 coordonnées : la dimension reste 3, mais w_rank change de .98847 à .59501. Le rang effectif n'est pas invariant sous tout changement de coordonnées. C'est une propriété de la diversité des mesures, non la preuve de leur dimensionalité physique.
- 160 mesures répétées quatre fois donnent 640 lignes mais exactement 160 valeurs uniques. L'ESS estimé passe de 118.31 à 115.37, tandis que la taille nominale quadruple; l'incertitude du calcul ESS demeure elle-même non négligeable.
- 80 valeurs identiques dans deux scénarios ont couverture 1 si 80 créneaux sont planifiés, .5 si 160 créneaux le sont. Impossible de mesurer cette qualité si le support n'est pas déclaré. 
- Exactement à d=4, pour tout n et facteur positif testé, T reste 0. Un coefficient multiplicatif n'explique donc pas la dynamique marginale.

### Autres candidats à étudier (non testés ici)
1. w_res = résolution de mesure / amplitude de fluctuation mesurée, ou inverse, dimensionless et explicitement lié à l'instrument. Nécessiterait des répétitions indépendantes ou une spécification de résolution fiable; ne jamais déduire le bruit par le seul résidu d'un modèle.
2. w_resp = réponse relative à une perturbation relative, observable sans dimension seulement si les grandeurs de référence, perturbations, unités et modèle de réponse sont déclarés indépendamment. À comparer à un modèle physique simple; le flot et la dimension doivent rester des observables distinctes.
3. w_scale = rapport de deux échelles physiques (temps, distance, énergie, cadence), déjà étudié à part en S93-A. Si l'échelle est le temps, préciser le temps de référence; pas ln d'une durée dimensionnée.

## Reproductibilité
Commandes depuis ce dossier, avec le fichier V3.4.0 exact dans le dossier parent :
```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
python run.py preheld
python run.py held
python run.py replay
sha256sum -c SHA256SUMS.txt
```
Le rejeu a recalculé les 8 premiers mondes HELD (40 observations) à l'octet près et reconstruit intégralement le résumé depuis les résultats archivés. Le rejeu n'a pas recalculé tous les champs bruts des 64 mondes HELD. Toutes les données sont simulées; aucun fichier humain, aucune modification de la théorie ni du monolithe. Python, NumPy, SciPy et scikit-learn sont indiqués dans ENVIRONMENT.txt.
