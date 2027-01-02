# S124-A — Géométrie intrinsèque et contrat de métrique

**Résultat scientifique : une dimension d'un nuage n'est pas nécessairement celle du système, et une invariance géométrique ne garantit pas une invariance de la métrique choisie pour l'estimer.** Le noyau V3.6.1 est conservé à l'identique. Aucun seuil physique ni changement de la référence 4 n'est adopté.

## 1. Campagne

Nouveaux générateurs synthétiques indépendants de S123 : 120 mondes (40 DEV, 80 HELD), D=1 à 10, 256 points dans R20, deux familles et 14 vues par monde. Total : 1 680 appels de batteries publiques (10 080 sorties). Les groupes HELD partagent uniquement le même protocole, pas les mêmes graines que DEV. Aucun apprentissage n'est nécessaire ici ; les seuils de comparaison sont fixés avant calcul. Tous les résultats sont présents.

- Affine anisotrope : d = rang affine.
- Graphe quadratique Y=(X,3X²) : immersion injective de rang local d, mais rang affine numérique 2d. Le rang n'est donc pas une méthode universelle de dimension intrinsèque.
- Bruit indépendant gaussien non nul : le support mathématique de l'observation devient R20, même si le système latent est resté d. La dimension finie réellement résolue dépend de l'échelle et du bruit ; ce n'est pas une erreur physique de dimension que l'on peut attribuer automatiquement.
- Projection : seulement q=max(1,d//2) coordonnées initiales sont observées. Dimension q et dimension d ne sont plus identiques.
- Les états et valeurs originaux de TwoNN/LB natifs, F3 non ordonné, PCA95 et rang sont préservés ; aucune moyenne entre eux.

## 2. Résultats sur les seuls 80 groupes réservés

| Mesure | MAE brut vs d | MAE rotation vs d | MAE standardisation vs d | stables rotation à 0,15 |
|---|---:|---:|---:|---:|
| TwoNN natif | 1,1000 | 1,1000 | 0,5367 | 80/80 |
| Levina–Bickel natif | 1,4700 | 1,4700 | 0,6648 | 80/80 |
| TwoNN F3 | 0,5328 | 1,0228 | 0,5328 | 28/80 |
| Levina–Bickel F3 | 0,6141 | 1,4470 | 0,6141 | 23/80 |

Une rotation orthogonale conserve les distances euclidiennes brutes. Mais F3 standardise les colonnes actives après sélection ; ce changement de métrique ne commute généralement pas avec une rotation. Les 80 rotations ont donc toutes franchi le contrôle brut, mais seulement 4/80 le contrôle standardisé (famille affine D1). Huit LB et quatre TwoNN F3 changent de signe autour de 4, sans changement latent. Inversement, les unités hétérogènes ou la standardisation préalable préservent les deux F3 dans 80/80 cas. Les métriques ont des invariances différentes : il ne s'agit pas d'un classement universel des estimateurs.

L'effet se renforce si un faible bruit active des coordonnées auparavant constantes. Pour sigma=.002, médianes toutes familles/dimensions confondues : F3 LB 13,2162, natif LB 4,0908, F3 TwoNN 14,0823, natif TwoNN 5,1284. Le rang vaut 20 en médiane. Le signe autour de 4 bascule chez 28/80 LB F3 et 29/80 TwoNN F3, contre 0/80 et 5/80 natifs. C'est cohérent avec la normalisation par écart-type qui redonne une échelle unitaire aux axes bruités : ce n'est ni la découverte d'une loi physique ni la preuve que le natif est insensible au bruit.

La projection donne MAE F3 LB 0,2282 vs q, mais il ne s'agit plus de mesurer d. La sélection F3 par multiset canonique (cap128) est aussi un changement d'acquisition : à support latent inchangé, seulement 50/80 LB et 17/80 TwoNN F3 restent dans 0,15 autour de leur valeur brute. Le protocole déclare ce changement au lieu de l'interpréter comme transition.

## 3. Contrat proposé C8/C9/C10 (hors monolithe)

Déclarer explicitement :
1. type de support observé (coordonnées d'espace, nuage sans ordre, ou plongement temporel), unités et métrique ;
2. acquis bruts, transformations, IDs de points appariés, budget, sélection, bruit/résolution connus ou inconnus ;
3. estimand (dimension intrinsèque, rang numérique, variance expliquée, dimension de l'espace ambiant, etc.) distinct de D physique ;
4. méthode et statut inchangés, provenance ; signature de métrique et qualification séparées des résultats.

Deux acquisitions ne sont qualifiées que si les déclarations et identifiants sont compatibles et les distances dans la métrique réellement employée proportionnelles. Le prototype utilise 32 identifiants déterministes. Les acquisitions projetées, bruitées ou sous-échantillonnées sont conservées mais ne sont pas déclarées comparables à la mesure brute. Les 80 cas de bruit à métadonnée manquante sont signalés ; même si on les déclare à tort comme identiques, le contrôle échantillonné détecte ici les 80 changements dans la métrique euclidienne. **Il ne détecte pas toutes les altérations possibles :** un stress post-hoc sur un point hors des 32 témoins échappe au contrôle partiel. Le contrat destiné à la production doit donc préférer un certificat de transformation vérifiable ou une vérification complète des distances appariées, sinon signaler un diagnostic partiel (et non une preuve). Une déclaration d'absence de bruit n'est pas une mesure indépendante.

**Mécanisme exact de la discontinuité en bruit.** Pour une colonne auparavant constante, devenue \(y=\sigma z\) avec z non constant et sigma positif, la standardisation donne \((y-\bar y)/sd(y)=(z-\bar z)/sd(z)\), quelle que soit l'amplitude sigma. À sigma=0, la colonne est exclue ; à sigma>0 elle contribue en principe à la distance standardisée indépendamment de son amplitude. Ce saut de métrique ne prouve aucune modification intrinsèque du système ; il justifie une qualification de résolution indépendante avant tout changement de métrique.

Le contrat conserve les estimations et n'essaie pas de calibrer chaque méthode à 4 ; il ne décide pas même si d est exact. Une comparaison géométriquement valide peut conserver un biais d'estimation important. Le rang du graphe et le biais natif sous anisotropie le démontrent.

C8 : observabilité/support ; C9 : métrique, unités, résolution ; C10 : plan d'acquisition. Le spatial traverse plusieurs classes ; ne pas classer automatiquement une vue en nouvelle dynamique sur une différence de métrique.

## 4. Rejeu

Exécuter depuis ce dossier (NumPy/SciPy déjà requis par le moteur) :
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --output resultats_rejeu.json
cmp results.json resultats_rejeu.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --results results.json --output audit_rejeu.json
cmp audit.json audit_rejeu.json
python plot.py --results results.json --directory .
```

Voir les JSON complets pour les états, franchissements, couvertures, signatures, et les erreurs par famille. Les graphiques sont descriptifs ; les données sont synthétiques exclusivement. Ce banc ne mesure aucune dynamique temporelle, ne fournit aucun test causal et ne valide ni le seuil universel 4 ni les 29 estimateurs temporels.
