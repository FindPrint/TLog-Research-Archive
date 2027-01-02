# S122-DX — Pourquoi la lecture de retour améliore-t-elle certains comparateurs ?

**Réanalyse exploratoire, non-confirmatoire.** L'échantillon HELD de S122-D a déjà été consulté; aucune nouvelle réserve, aucun changement de cadence, de qualification ni de monolithe. Source indépendante de S121 mais même source et mêmes 32 GUV que S122-D : Jahl & Parthasarathy (2021), [article primaire](https://doi.org/10.1016/j.bpj.2021.11.020), [méthodes](https://pmc.ncbi.nlm.nih.gov/articles/PMC8715235/), [supplément officiel](https://ars.els-cdn.com/content/image/1-s2.0-S0006349521009899-mmc1.zip). Le fichier source n'est pas redistribué. Voir le dossier D pour provenance, 18 refus conservés, cadence et limitations. Les 17 DEV et 15 HELD correspondent à des GUV distincts, pas à des sessions instrumentales indépendantes prouvées.

## Résultat

À toutes les échelles, prédiction par le préfixe des fréquences du suffixe (sans recouvrement temporel entre parties), distances aux mêmes rayons, MAE par GUV de poids égal. Aucune interprétation en dimension physique. Les probabilités radiales mesurent une présence dans un disque à échéance fixée, pas le premier retour.

| Modèle | MAE radial HELD | MAE signé HELD |
|---|---:|---:|
| Empirique | .056173 | .039623 |
| Gaussien isotrope, zéro moyenne, MSD brut | .073175 | .134736 |
| Gaussien isotrope, zéro moyenne, variance centrée | .230863 | .117519 |
| Gaussien anisotrope, zéro moyenne, covariance centrée | .234867 | .117416 |
| **Moyenne observée + covariance isotrope centrée** | **.052669** | **.037444** |
| Gaussien complet, moyenne + covariance | .054436 | .038189 |
| Mélange 25 % empirique + 75 % complet (DEV uniquement) | .054517 | .038326 |

L'essentiel du signal exploitable provient ici du déplacement moyen orienté et persistant. Soustraire la dérive et prétendre prédire la trajectoire brute détruit cette information. L'anisotropie seule n'y remédie pas. Le modèle complet ne se sépare pas du modèle « moyenne + isotrope » (différence full−drift dans la MAE radiale +.001767, intervalle nominal simultané compatible avec zéro). L'amélioration du modèle complet par rapport à l'empirique signé est faible (+.001434) mais l'IC bootstrap stratifié nominal Bonferroni à famille 95 % est [.000117,.002888]. Ces intervalles utilisent 20 000 rééchantillonnages des GUV à l'intérieur de chaque composition et 12 comparaisons contre full; ils ne constituent pas une preuve confirmatoire, ne garantissent pas l'indépendance des sessions et ne couvrent pas toutes les hypothèses exploratoires de ce projet.

À 0.1/0.2/0.4 s nominales, fraction médiane du MSD du préfixe expliquée par la moyenne : .360/.516/.709; cosinus médian de la direction entre préfixe et suffixe : .991/.990/.989. Vitesse de déplacement du préfixe ~1.8 µm/s aux trois échelles, suffixe ~1.6 µm/s. L'anisotropie médiane (ratio des valeurs propres) passe de 1.56 à 2.30 préfixe. La lecture signée isotrope brute se dégrade de .05714 à .22049 lorsque le lag augmente; le modèle moyenne + isotrope de .01779 à .05854. La plus grande amélioration radiale sur iso brut est au rayon .44 µm (.10159 → .06932). Pour la composition 18, MAE signée .18378→.01520; pour 20, la lecture complète est légèrement meilleure que dérive seule. Ces décompositions sont descriptives, sans sélection d'une composition favorable.

Les pentes logarithmiques médianes par GUV sur les trois lags réels sont 0.9990/1.0047 pour la norme du déplacement moyen (préfixe/suffixe), contre .8573/.9075 pour le MSD centré. Cette décomposition est compatible avec un mouvement moyen quasi linéaire en temps plus une dispersion centrée proche d'une loi linéaire, mais sur seulement trois échelles. Le déséquilibre signé vectoriel (P(x>r)−P(x<−r), P(y>r)−P(y<−r)) conserve aussi son orientation : pour r=.22 µm, cosinus médian .983/.989/.982, norme médiane du préfixe .393/.670/.983. Au plus grand rayon et au plus petit lag, les 15 paires sont nulles et l'orientation est indéfinie, sans imputation. Tous les rayons/lags sont dans le JSON.

L'autocorrélation des indicateurs rappelle que les paires de déplacement chevauchantes ne sont pas indépendantes : rapport médian ESS/nominal 51.2 %, 31.9 %, 17.3 % aux trois lags; minima 12.4 %, 11.3 %, 4.9 %. L'ESS utilise la somme initiale positive des paires d'autocorrélations, seulement descriptivement; indicateurs constants exclus (231,175,182 parmi les 450 indicateurs de chaque lag sur HELD). Le rééchantillonnage utilise les GUV, jamais les paires.

## Explication mathématique (contrefactuel exact)

Pour X~N(μ,Σ), −X~N(−μ,Σ); les deux distributions ont exactement la même loi de ||X|| et le même MSD. Pourtant P(X₁>r) et P(X₁<−r) s'échangent. Par exemple μ=(.25,−.13) µm, Σ=[[.10,.03],[.03,.06]] µm², r=.22 µm : probabilité du disque .160339 dans les deux cas; x+ .537790 contre .068604; y+ .076521 contre .356652. Les statistiques radiales ou agrégées ne récupèrent donc pas la direction, même dans un modèle élémentaire. Une carte signée vectorielle ajoute ici une lecture utile, pas une preuve de loi universelle. La décomposition MSD=||μ||²+trace(Σ) est exacte.

## Limites et recommandation

La vitesse stable peut refléter une translation de la vésicule, une dérive instrumentale ou le mouvement de l'objet; les coordonnées projetées ne permettent pas de séparer ces mécanismes. Ni la grosseur du MSD brut ni son exposant ni le score prédictif ne justifient une dimension physique, un régime universel ou le seuil 4. La prochaine acquisition utile est un repère simultané (vésicule ou points fiduciaires) ou une observation de géométrie et de mouvement indépendantes; déclarer les axes, comparer le brut, le relatif et la dérive, conserver les deux signes et mesurer la résolution. Ne pas ajouter automatiquement une correction ou un nouveau régime au monolithe.

## Rejeu

Cette extension est un delta du dossier S122-D, avec le script original et son protocole intacts. Placer les dossiers `D/public` et `DX/public` sous le même répertoire `s122`; récupérer le ZIP officiel directement et vérifier son SHA-256 dans D/protocol.json avant de lancer :

```sh
python s122/DX/public/extension.py --source /chemin/supplement.zip --original s122/D/public/results.json --out /tmp/resultats_DX.json
cmp /tmp/resultats_DX.json s122/DX/public/results.json
```

Le second rejeu de la même procédure est identique à l'octet près. 4 320 comparaisons aux prédictions historiques, 1 440 aux cibles historiques et 9 assertions de symétrie exactes. Qualification des résultats numériques uniquement; aucun effet physique causal ou nouvelle loi certifié.
