# S78-D — Géométrie de Cantor et réponse stochastique contrôlée

**Résultat : 1/9 portes, exclusivement structurelle ; 0/6 portes prédictives.** Aucune modification de V3.2.5, aucune validation de la référence 4 ni du réseau H8 comme taxonomie de régimes physiques. Ce banc est synthétique et indépendant de S77-D (relaxation de modes gaussiens). Nous séparons ici la dimension idéale d'une mesure fractale, les modes de rafraîchissement stochastique et la réponse moyenne à une intervention.

## Protocole et provenance

- Source : `TLog_V3_2_5_Universel_Candidate.py`, SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`, copie locale nommée `monolith.py`, inchangée. Aucune donnée humaine ni externe.
- Protocole/code pré-DEV `PRE_DEV.sha256` ; le pilote a utilisé seulement le groupe DEV 0. Les 28 groupes DEV (56 réponses appariées, 168 batteries), 40 groupes REF et les **732 modèles Ridge réellement ajustés** sont gelés. Le parent a vérifié la sauvegarde privée à l'octet près avant autorisation de HELD (commit `5fd50894de6a1d78652771bf5ca5972cdbec1f9d`, empreinte ZIP global pré-réserve `2257aa71ff01a40624763a498a7a28ee27079b879f3ab114582f3ac2d83ece88`). L'archive locale D pré-réserve SHA `4dcad2031e7593d3d4a0fbc067be0607c4f5fd613ca10899c8eff3951548c59b` contenait les coefficients, prétraitements, REF, sources de protocole et empreinte DEV complète. Aucune refonte après réserve.
- Réserve : 40 groupes indépendants, 80 mécanismes appariés, 240 batteries F3 qualifiées de 29 champs ; 40 nouveaux témoins du nul. 64 800 probabilités de réponse estimées ; seules 40 unités indépendantes dans les comparaisons principales, jamais les fenêtres ou prédictions.
- Les coordonnées de Cantor idéales ont K=10 ou 12, ratio r<1/2, dimension exacte $D=K\ln2/(-\ln r)$. Le calcul est sur 18 chiffres tronqués et des flottants, donc la dimension asymptotique de cet ensemble fini n'est pas D : les estimateurs sont des approximations à résolution finie. Les mêmes nuages IID sont réutilisés à l'identique par construction entre réponses rapides et lentes d'un groupe. Géométrie stationnaire commune ne signifie pas réponse commune.
- Deux mécanismes d'entraînement (rafraîchissement par chiffre / global), deux mécanismes transférés jamais entraînés (par coordonnée / par couche de chiffres, rétentions hétérogènes). L'espérance physique du modèle après initialisation 1 versus 0 est exactement $R(h)=K^{-1}\sum_{ij}w_j a_{ij}^h$. Les deux traces sont simulées avec innovations indépendantes et bruit de capteur, pas des essais matériels simultanés. La cible est cette espérance analytique, **pas** un événement binaire observé ; la perte est MSE sur l'espérance, non Brier sur réalisation.
- Fenêtres de 64,128,256 pas ; horizons de 16,64,192. Comparateurs à information égale, chaque préfixe donne 2w lectures. La géométrie directe est un contrôle distinct et n'est pas offerte comme prédicteur. Pas de vérité D ou de rétention a donnée au modèle. K est un nombre déclaré de coordonnées, non un effectif indépendant. Les sorties historiques conservent séparément les 29 valeurs et qualifications, sans fabriquer une dimension moyenne.
- Les tests appariés de performance utilisent le gain MSE, marge 0,01, bootstrap par groupe 4096, randomisation de signe 16384 (interprétation dépendante de l'hypothèse de symétrie) et correction Holm sur les six comparaisons primaires. Les comparaisons exploratoires restent descriptives.

## Résultats principaux

| Porte | Objet | Gain MSE (positif favorable) | IC95 % apparié | Holm | Passe |
|---|---|---:|---:|---:|---|
| G1 | +29 vs simple (9 orientations) | -0,00155644 | [-0,00337435 ; +0,00025850] | 1 | NON |
| G2 | +rang C7 vs simple | ~0 (−8,3e−19) | bruit d'arrondi | 1 | NON |
| G3 | +T(r4, log n) vs d+n,K | -0,00005322 | [-0,00010791 ; -0,00000041] | 1 | NON |
| G4 | r4 log vs r2 log | -0,00004099 | [-0,00010721 ; +0,00002222] | 1 | NON |
| G5 | r4 log vs r8 log | -0,00002306 | [-0,00015347 ; +0,00010783] | 1 | NON |
| G6 | r4 log vs r4 linéaire | +0,00007449 | [-0,00010848 ; +0,00026757] | 1 | NON |
| G7 | Erreur absolue médiane ≤0,5 + exact D=4 dans ±0,25, taux ≥80 % pour les deux estimateurs | Voir géométrie | - | - | NON |
| G8 | Nuage stationnaire partagé par construction, identité exacte de D et empreinte | Contrôle structurel | - | - | OUI |
| G9 | Nul C7 : taux ≤5 %, borne supérieure Wilson ≤15 % | 4/40 ; 10 % ; borne 23,05 % | - | - | NON |

Les MSE moyennes du modèle simple et du modèle +29 sont respectivement 0,022915 et 0,024471 (+6,79 % d'erreur relative). Aucun apport prédictif général ne respecte les seuils. Pour le rang C7, les neuf ajustements DEV constatent une colonne inactive (rang saturé, variable non résolue) ; le gain de l'ordre de 1e−18 est un résidu d'arrondi, pas un effet.

Les modèles groupés sont descriptifs, pas de nouvelles portes : H8 C2 rugosité 0,021611 (localement mieux), C3 0,023145, C5 0,024032, C6 0,023276, famille de rayons locaux 0,023567. C1 est ici confinement analytique de l'état dans [0,1]^K, C4 réponse stochastique mesurée par R(h) et non criticité démontrée. Les colonnes C7 et C8 sont transversales. Le fichier `held/atlas.json` recense les neuf orientations, ajouts/retraits des 29 champs, 4 regroupements H8, paires, famille rayons locaux, et cartographie individuelle selon 28 types de quantité et 23 sources partagées. Ces cartographies d'estimands ne sont pas des ajustements supplémentaires ni des moyennes de dimensions.

## Géométrie, dimension 4 et réponse

À géométrie appariée identique, les deux rétentions produisent des réponses distinctes dans 40/40 groupes pour chacun des horizons. Les vraies réponses moyennes (rapide/lente) valent 0,20790/0,83269 (h16), 0,01896/0,58002 (h64), 0,00036/0,37565 (h192). La dimension ne permet pas seule de trancher. Le support de l'état est borné et le modèle stochastique ; une valeur positive de MaxLyapunov descriptive ne démontre pas un chaos déterministe. Le champ est non estimable sur 80/80 préfixes w64 ; parmi 80/80 estimables à w128 et w256, respectivement 67 et 75 ont un signe positif brut.

Sur nuages géométriques directs n=256 (40 indépendants), les erreurs absolues médianes TwoNN 1,16328 et Levina–Bickel 2,99507 sont trop importantes. Sur les 8 groupes exactement D=4, **0/8 pour les deux** est à ±0,25, sans refus. Ce contrôle ne mesure pas la spécificité d'une classe critique.

Sur les plongements temporels de la différence de réponse (m6, tau2, 256 points), le signe autour de 4 bascule lorsque seuls les paramètres d'observation changent :

| Contrôle | TwoNN bascules /80 | Levina–Bickel bascules /80 |
|---|---:|---:|
| m6→3, n256 | 28 | 51 |
| m6→12, n256 | 11 | 19 |
| même portée nominale 256 slots, n128, stride2 | 19 | 26 |
| même portée nominale 256 slots, n64, stride4 | 26 | 38 |

Les 80 comparaisons de chaque case sont estimables. Les portées premier-dernier timestamps diffèrent de quelques pas (slot-span contrôlé, pas la durée exacte premier-dernier). Aucune intervention physique nouvelle durant ces changements de lecture. Les API point historiques n'appliquent pas d'exclusion temporelle ; ces estimations en plongement sont descriptives et ne sont pas des estimateurs de D du nuage direct.

Pour les modèles groupés sur n variable (9 fenêtres/horizons à coût identique), MSE moyenne d+n,K 0,025216, r4 log(n) 0,025269, r2 log 0,025229, r8 log 0,025246, r4 linéaire 0,025344, r4 racine 0,025319, r4 log(K) 0,025207. Aucune préférence unique pour 4 ni le logarithme. À support complet, $T_r=(d-4)\ln n+(4-r)\ln n$ : comme log n est déjà une entrée, les trois références ont même espace de colonnes d'une régression non régularisée, sauf effets de masques/transformations. En Ridge, régularisation et mises à l'échelle peuvent différencier les résultats sans nouvelle information. On ne peut pas convertir un gain éventuel en validation de la valeur physique 4. Voir `THEORY_NOTE.md`.

## C7 vs C8 : qualification distincte

C7 teste uniquement le nul nommé « aucune impulsion initiale », statistique |moyenne des huit premiers y|, enveloppe empirique de 40 REF et p minimal 1/41. Les 80/80 réponses contrôlées sont rejetées par ce test, mais 4/40 nulles nouvelles aussi (10 %). Les strates fixées et hétérogènes REF rendent cette enveloppe descriptive ; aucune garantie d'échangeabilité générale. Le test ne valide pas la causalité, le chaos, ni une nouvelle phase.

C8 : la moyenne scalaire des coordonnées est une ligne de rang un (<K), et la réponse scalaire est mesurée, mais les réponses individuelles ne sont pas identifiées par cette ligne seule. Les différences de dynamique peuvent modifier les lois temporelles. Nous ne prétendons pas à une non-identifiabilité de tous modèles à partir de toutes les observations possibles. Cette distinction est précisément la limite qu'une mesure complémentaire peut lever, indépendamment du résultat de C7.

## Reproductibilité

Placer le monolithe gelé sous `monolith.py` à côté de ce fichier (téléchargement direct de la version historique vérifiable) :
https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/e9cfeff6a621582d2350af3390e771da53f55758/TLog_V3_2_5_Universel_Candidate.py

```bash
sha256sum -c MANIFEST.sha256
sha256sum -c FROZEN.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s78d.py dev --output dev_replay --workers 2
cmp dev/fit.json dev_replay/fit.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s78d.py held --output replay --workers 3
python atlas_s78d.py replay
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_s78d.py replay
```

DEV, REF, fit : 3/3 fichiers identiques à l'octet près (2→3 workers). HELD groupes, nulls, prédictions, pertes, résumé et atlas : 6/6 identiques à l'octet près (2→3 workers), audit 38 216 contrôles dont 4 896 identités de référence/échelle, résultat audit identique. Une revue indépendante a également recalculé les probabilités et estimateurs géométriques (voir corpus indépendant S78-V). Ce nombre de contrôles n'est pas un nombre de groupes expérimentaux. La stricte identité est attestée dans cet environnement épinglé seulement ; la portabilité sur un autre système doit être qualifiée séparément.

Toutes les données sont synthétiques, les résultats négatifs et empreintes pré-réserve sont conservés. Aucun résultat n'autorise à déplacer le seuil 4, à appeler C6 une preuve de chaos ni à incorporer une nouvelle formule ou classe au monolithe.
