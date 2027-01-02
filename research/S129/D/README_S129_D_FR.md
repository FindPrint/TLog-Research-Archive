# S129-D — La géométrie peut précéder, accompagner ou suivre le ralentissement

**Résultat : la combinaison d'une lecture spatiale et d'une lecture temporelle améliore nettement la distinction des scénarios dans le domaine développé, à nombre de lectures égal. Aucun avantage général des 29 champs ajouté aux comparateurs, ni causalité universelle de la géométrie sur le ralentissement, n'est démontré.** V3.6.4 inchangée.

## 1. Modèle et expérience

68 groupes indépendants : D1/D2 32 DEV (24 TRAIN +8 CAL), 24 HELD ; D3 12 TRANSFER entièrement réservés. Six mondes appariés par groupe, 408 mondes primaires plus 24 alias d'horloge réservés. Quatre epochs stationnaires indépendantes à conditions déclarées. 3 552 demandes sémantiques F3, 1 592 batteries réellement uniques par déduplication exacte, 103 008 slots de champs.

Réseau périodique de 128 sites, pas spatial unité : (128), (16,8) ou (8,4,4). Les formes et étendues physiques sont différentes, donc la réserve D3 est un transfert de géométrie aussi et non l'effet causal isolé de D. L'équation linéaire stochastique de réaction-diffusion a chaque mode de Laplacien de valeur propre μ amorti au taux λ+κμ. Le forçage q=λ est choisi explicitement ; la covariance stationnaire du mode vaut q/(λ+κμ)=1/(1+ℓ²μ), où ℓ=√(κ/λ). Le temps de retour uniforme est 1/λ. Les transitions temporelles gaussiennes exactes sur Fourier sont indexées en temps physique simulé déclaré, non en pas d'un algorithme d'échantillonnage de configurations physiques.

Six scénarios imposent des ordres différents; le ralentissement λ/4 apparaît dès epoch2 dans PRE/SYNC/POST/CANCEL, et n'apparaît jamais dans GEOM_ONLY/NULL :

| Monde | Longueur de Green ℓ |
|---|---|
| PRE | double dès epoch1 |
| SYNC | double dès epoch2 |
| POST | double dès epoch3 |
| CANCEL | constante malgré ralentissement (κ/4) |
| GEOM_ONLY | double dès epoch1, sans ralentissement |
| NULL | constante, sans ralentissement |

C'est un modèle de retour linéaire stable conditionnel, pas une transition de phase observée. L'ordonnancement est imposé par contrôle des paramètres afin de tester l'identifiabilité, pas découvert dans des données réelles. La dimension spatiale vraie D ne change jamais, et reste inférieure à 4 pour les six situations.

### Mesure indépendante de retour

Après les observations passives, un pulse ponctuel idéal est propagé noiseless par le semi-groupe physique à t=1 et t=4. Le témoin indépendant est construit à partir du mécanisme, non d'estimateurs temporels ou d'étiquettes :

- Masse totale M(t)=exp(−λt), la diffusion conservant la masse : λ=−ln(M4/M1)/3.
- Premier harmonique spatial normalisé F1(t)/M(t)=exp(−κ μ1 t), donc κ=−ln((F1_4/M4)/(F1_1/M1))/(3 μ1).
- ℓ=√(κ/λ), longueur spectrale de Green du modèle discret, pas rayon géométrique universel.

Les 1 728 réponses (primaires + alias) confirment ces identités à moins de 1e−10 sur λ, κ et ℓ. Le pulse est un contraste idéal simulé sans bruit d'acquisition; mesurer ce retour dans un système physique réel nécessite de qualifier l'intervention, l'instrument, le transport et les frontières. Ne pas assimiler cette identité à une loi générale de transfert. Aucune lecture de réponse n'est fournie aux classifieurs passifs.

## 2. Mécanisme de l'information et limites de précurseur

1. **PRE et GEOM_ONLY** ont exactement les mêmes observations temporelles et spatiales lors des deux premières epochs dans chacun des 68 groupes, mais des taux futurs différents. Même si ℓ était connu parfaitement, la hausse de ℓ n'est pas un précurseur universel du ralentissement. Avant epoch2 aucun classifieur de ces observations ne peut les départager mieux que 1/2 sous choix forcé équilibré.
2. **CANCEL et NULL** ont exactement la même covariance stationnaire spatiale et les mêmes instantanés à toutes les epochs, car ℓ et q/λ sont constants. Le retour physique ralentit pourtant de facteur quatre dans CANCEL. PRE et GEOM_ONLY ont aussi des géométries spatiales égales sur tout l'horizon, puisque leur ℓ suit la même séquence. Cette seconde paire, révélée par la vérification descriptive, renforce le plafond de 4/6 pour un classifieur SPACE uniquement dans les six mondes équilibrés. Les prédictions des deux paires sont exactement identiques dans les classifieurs LR et ET SPACE en HELD et TRANSFER.
3. **Horloge cachée** : λ,κ,q divisés par quatre et dt multiplié par quatre conservent les transitions discrètes et la loi stationnaire. CLOCK_CANCEL et NULL donnent exactement les mêmes données brutes tout en ayant des retours physiques différents. Dans 24 groupes réservés, 2 784 champs post-changement (2 epochs, 2 fenêtres et 29 champs) sont tous identiques. Déclarer dt physique=4 au lieu de dt=1 laisse encore tous les 2 784 valeurs/statuts/unités des 29 identiques dans cette batterie. Ce résultat ne veut pas dire que les champs physiques ont été recalibrés : beaucoup d'estimands sont sans dimension ou par pas. L'horloge indépendante qualifie le temps, et le pulse en temps physique attribue λ/4 sous le modèle déclaré.

Ainsi, les signatures géométriques ne sont pas universellement des indicateurs de criticité : un flux peut changer parce que le transport change, ou rester spatialement identique pendant que le retour ralentit. Dans HELD, moyenne λ passe de 0,13551 à 0,03388 pour CANCEL, tandis que ℓ reste 1,09966. Lag-1 médian PRE baisse 0,6422→0,5170 quand la géométrie change seule, puis monte 0,8003 quand λ baisse ; GEOM_ONLY a la même baisse initiale mais un λ constant ensuite. Cet exemple explique une orientation possible des désaccords, sans loi de cascade causale générale.

## 3. Acquisition à coût égal : où est l'apport des 29 ?

Par epoch, TIME mesure 128 temps en un site, SPACE 128 sites dans un instantané indépendant, MIX 64 dernières mesures temporelles et 64 sites réellement sélectionnés. Comparateurs directs : moments, ACF, spectres et AR du temps ; projections de Fourier et variogrammes orientés par axe, paires effectivement disponibles et coordonnées explicites en espace. Aucun site absent imputé ; aucune grille aplatie en signal temporel artificiel. Les 29 F3 sont mesurés sur les fenêtres temporelles qualifiées de 128 ou 64, avec toutes valeurs/statuts, familles, individus et profils signés entre les epochs ; pas de moyenne des ancres.

Analyse supervisée du type d'ordre entre paramètres sur les **quatre** epochs. Elle utilise donc des observations après le changement dans cette campagne et n'est pas une prévision prospective de la date de ralentissement. Groupes TRAIN/CAL/HELD disjoints, transformations apprises sur TRAIN, aucune donnée de retour ou paramètre latent prédicteur. Brier multiclasse somme des carrés (plus bas = mieux) :

| Représentation | HELD LR | HELD ET | TRANSFER LR | TRANSFER ET |
|---|---:|---:|---:|---:|
| TIME classique | 0,382632 | 0,371860 | 0,501197 | 0,312661 |
| SPACE classique | 0,348693 | 0,354581 | 0,425166 | 0,444137 |
| MIX classique | 0,166861 | 0,180957 | 0,194883 | 0,318996 |
| MIX+29 | 0,197918 | 0,173320 | 0,248980 | 0,333900 |
| MIX+29+signes | 0,220827 | 0,180322 | 0,270881 | 0,326711 |

**3/12 comparaisons franchies, une porte conjointe HELD : TIME→MIX.** Gain LR 0,21577 et ET 0,19090, IC groupés Bonferroni bornes basses positives. En transfert D3, LR confirme (gain 0,30631), ET ne confirme pas (−0,00633). Le gain de l'acquisition complémentaire n'est donc pas universel ; celui des 29 et des profils signés ne franchit aucune porte conjointe. Coût en lectures identique, pas en temps physique/capteurs d'une application réelle.

Par les 15 familles et 29 individus, CAL sélectionne C2+C6 pour LR et SpectralRegime pour ET. Sur ET, SpectralRegime donne un petit gain local par rapport à MIX HELD (0,167729 vs 0,180957) et TRANSFER (0,302874 vs 0,318996) ; c'est une sélection exploratoire, aucun critère confirmatoire multiplicité prévu pour cette combinaison. Le choix C2+C6 LR ne bat pas MIX. Il faut donc conserver les champs, comparer leur apport conditionnel, sans imposer l'ajout de tous.

Le fichier descriptif conserve les montées, baisses, catégories, refus et franchissements de 4 de chaque champ séparément. Entre epochs1 et2 sur HELD, D2/InformationD1 franchissent 4 dans 5/24 et 11/24 PRE, 10/24 et 16/24 CANCEL, mais aussi 5/24 et 11/24 GEOM_ONLY et 8/24 et 12/24 NULL. Ces estimands temporels ne sont pas la dimension spatiale D et leurs signes ne certifient pas un mécanisme.

## 4. Rôles C1–C10

C1 et C2 : étendue et texture mesurée, qui dépendent du support et du transport. C3 : géométrie de Green / structure spatiale conditionnelle et estimands géométriques observés, distincts. C4 : retour physique spécifique λ quand l'intervention et sa loi sont qualifiées. C5 : interactions et signatures combinées; C6 : aucune preuve de chaos ici (processus linéaires stables). C7 : vrais nuls et aliases; C8 : impossibilité de distinguer les mondes par une observation particulière; C9 : horloge, support, résolution, distinction D/estimand; C10 : choisir une acquisition complémentaire sous budget et la qualifier indépendamment.

Aucune nouvelle classe démontrée, ni nouvelle version de TLog. La suite scientifique devrait garder les longueurs de Green, les taux de retour et les estimands de texture/dimension comme mesures différentes, croiser forcing et transport indépendamment, puis confirmer sur de véritables mesures de réponses perturbatives. La référence 4 reste hypothèse, et la notion de CSD n'est pas synonyme de toute criticité ou de chaos.

## 5. Reproductibilité

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --core /chemin/TLog_V3_6_4_Universel_Candidate.py --output evidence_rejeu.json --workers 1
    cmp evidence.json evidence_rejeu.json
    python analyze.py --evidence evidence_rejeu.json --output results_rejeu.json --workers 1
    cmp results.json results_rejeu.json
    python audit.py --core /chemin/TLog_V3_6_4_Universel_Candidate.py --evidence evidence_rejeu.json --results results_rejeu.json --output audit_rejeu.json
    cmp audit.json audit_rejeu.json
    python describe.py --evidence evidence_rejeu.json --output descriptive_rejeu.json
    python plot.py --results results.json --descriptive descriptive.json --directory .

Audit indépendant : 152 349 assertions, 156 appels effectifs F3 recalculés (4 524 champs), y compris horloge déclarée, supports constants/trous/courts refusés. Rejeu des mesures, analyses et diagnostics ; protocole et semences gelés, aucune modification V3.6.4. Données exclusivement synthétiques.
