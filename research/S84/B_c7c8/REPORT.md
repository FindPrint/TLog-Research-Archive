# S84-B — C7/C8, métrologie du détrendage causal : réserve confirmatoire

## Conclusion

La qualification du **support** et du **modèle nul** change radicalement les alertes, sans évolution de la dynamique physique. Le résultat est particulièrement fort lorsqu'une interruption force une réinitialisation du passé disponible. En revanche, le détecteur testé ne satisfait pas les critères d'adoption préfixés (3/7 seulement, dont deux garde-fous logiciels). V3.3.0 reste inchangée. Le détrendage n'est pas une opération universellement bénéfique et ne doit jamais être automatisé comme preuve de changement physique.

## 1. Témoin mathématique exact — C8

Sur un bruit IID de variance σ², à pas régulier, à partir de n points strictement passés, le résidu d'extrapolation affine est

r(t) = x(t) − Σ w(j) x(t−n+j), où w(j)=2(3j−n+1)/[n(n−1)], j=0,…,n−1.

La somme des poids vaut 1, le premier moment vaut n. L'observation courante est indépendante du fit : la variance est σ²(1+Σw²). Les résidus de fenêtres glissantes pleines de longueur fixe partagent des observations et leur covariance n'est plus nulle :

Var(r)/σ² = (n+1)(n+2)/[n(n−1)],

ρ(r,lag1) = −4/[n(n+1)].

Les deux identités sont contrôlées en opérations rationnelles exactes sur n=2,3,4,8,16,32,64,128. n=2 est un témoin algébrique, pas un paramètre permis par le monolithe (minimum 3). Le ratio variances n=16/n=64 vaut 4284/3575=1,1983 : **19,83 % de variance de plus à l'amorçage**, sans changement de la source IID. À fenêtre pleine 64, le multiplicateur vaut déjà 715/672=1,0640. La corrélation lag-1 théorique ne vaut pas pour le mélange des tailles croissantes ni pour un axe irrégulier, un estimateur robuste, une série autocorrélée ou une autre politique d'interruption. Elle est distincte de notre témoin empirique de fenêtre normalisé par l'énergie, qui n'est pas une corrélation de Pearson.

## 2. Protocole et contrôles C8

Gel pré-HELD : SHA-256 97a516155c02290c1744535c5400c2a629f0a7355b7ebcdc8cbf6a0fa858f3d4 (62 105 octets). Sauvegarde privée relue au commit 8d72e83… avant GO le 29 décembre 2026 à 13:08 UTC. PROTOCOL.md et critères inchangés après gel; audit séparé.

V3.3.0 candidate scellée SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3. Une matrice indépendante d'extrapolation affine est calculée par moindres carrés; les 2 880 trajectoires réservées reposent sur cet opérateur indépendant efficace. 72 trajectoires DEV puis 144 comparaisons HELD (premières quatre de chaque contexte/alternative, choix figé) contrôlent les résidus contre V3.3.0 réelle : erreur absolue maximale DEV 5,29e−14, HELD 1,01e−13. Masques et bornes de fit exactement égaux, invariance de préfixe exacte. Aucun futur ni chevauchement d'interruption. Pas de compactage. Les horizons 8,16,32 points et fenêtres de détrendage 16–64 ne sont pas des échelles physiques universelles. Sur les six géométries prédéfinies, les créneaux et le nombre de fenêtres examinées sont :

| Contexte | Créneaux admissibles / pleins | Micro / Méso / Macro (mixte) | Plein uniquement |
|---|---:|---:|---:|
| IID, AR, MA, dérive affine | 208 / 160 | 51 / 49 / 45 | 39 / 37 / 33 |
| Lacunes et réinitialisations | 172 / 44 | 40 / 34 / 22 | 9 / 5 / 1 |
| Axe irrégulier déclaré | 192 / 96 | 46 / 42 / 34 | 22 / 18 / 10 |

Deux vues courtes (12 et 24 observations) ne permettent pas simultanément les trois horizons; le détecteur s'abstient, respectivement 0/12 et 8/24 résidus disponibles. Les six contextes fixes ne sont pas un échantillon aléatoire d'axes. L'axe irrégulier est un axe d'espacement déclaré et non certifié comme temps physique.

## 3. C7 : calibration globale des modèles nuls

Unité statistique = trajectoire indépendante, pas fenêtre. CAL-A 128 groupes et CAL-B 199 groupes par contexte et méthode, graines distinctes; les modes partagent les mêmes groupes lorsqu'ils utilisent la bonne famille. Seuil par rang empirique conservateur, p=(1+# maxima de calibration ≥ score)/200, α=.05. Un score global maximise neuf statistiques normalisées (3 horizons × 3 témoins simples : moyenne absolue, log-énergie absolue, produit lag-1 normalisé par énergie). Il n'y a pas neuf tests locaux indépendants. Les tests ne portent pas sur les 29 champs ou une taxonomie physique; ces témoins simples isolent la métrologie de l'opérateur. Le mécanisme nul est déclaré et connu en simulation, et non appris automatiquement.

| Mode | Nul global, 960 groupes | IC95 % Wilson | Détection variance post événement, 384 groupes | Détection niveau post événement |
|---|---:|---:|---:|---:|
| R — brut, famille et masque corrects | 58 (6,04 %) | [4,70 ; 7,73] % | 357 | 370 |
| U — nul brut appliqué au résidu | 35 (3,65 %) | [2,63 ; 5,03] % | 302 | 234 |
| O — nul IID appliqué aux autres familles | 277 (28,85 %) | [26,08 ; 31,80] % | 287 | 244 |
| F — référence fenêtre pleine, test mixte | 115 (11,98 %) | [10,08 ; 14,19] % | 348 | 285 |
| M — même opérateur, famille et support | 43 (4,48 %) | [3,34 ; 5,98] % | 364 | 279 |
| W — support plein dans référence et test | 38 (3,96 %) | [2,90 ; 5,39] % | 332 | 249 |

Pour les alternatives, seul le premier franchissement global situé après ou au créneau 144 est compté ; les pré-alertes et absences d'alerte restent des échecs. Une fenêtre qui contient l'événement sert au constat après événement, pas à l'anticipation.

### Effet du support

F→M : 115→43 fausses alertes (−7,50 points; IC95 % bootstrap apparié stratifié [−9,17 ; −5,94] points, Holm 1,59e−20). Avec lacunes, 46/160→5/160. Les trois horizons ne réagissent pas de la même façon : 26→16, 49→19, 67→14 alertes respectivement micro, méso, macro. Ces sous-comptes se recouvrent; le test global reste à l'unité trajectoire et n'est pas leur somme. L'effet F/M combine la distribution à l'amorçage et le nombre différent de fenêtres scannées; ne pas attribuer tout le gain à la variance théorique seule.

### Effet du choix du nul

O→M : 277→43 (−24,38 points, IC95 % [−25,94 ; −22,71], Holm 1,12e−59). Tous les AR(0,75) stationnaires, 160/160, sont alertés sous référence IID O, contre 6/160 pour M. Les MA(−0,65) donnent 90/160 contre 7/160. Le nul inadéquat crée ainsi un motif apparent d'évolution dynamique. Cette correction exige de connaître ou qualifier indépendamment la famille; rien ne prouve que l'on puisse toujours la déterminer sur les mêmes observations.

### Effet de l'opérateur

U fournit moins de faux positifs que M sur ce banc (35/960 vs 43/960), mais ne démontre pas une calibration correcte, et la différence n'est pas significative (U−M = −0,83 point, IC [−1,77 ; +0,10], Holm .134). La dérive affine déclarée produit zéro fausse alerte U, potentiellement au prix de sensibilité. Un détecteur qui ne déclenche jamais n'est pas automatiquement bien calibré.

Critère1 exigeait en plus borne Wilson ≤12 % dans CHAQUE contexte. Le contexte IID M produit 12/160, borne sup 12,65 %; le taux global raisonnable ne franchit donc pas la porte.

## 4. Sensibilité et abstention

| Alternative (384 groupes chacune) | R brut | M résidu | W résidu plein | U référence brute non transformée |
|---|---:|---:|---:|---:|
| Variance ×2.5 en écart-type | 357 | 364 | 332 | 302 |
| Saut de niveau +2 | 370 | 279 | 249 | 234 |
| Pente +.09 | 371 | 280 | 248 | 219 |
| Mémoire AR0,92 après événement | 341 | 330 | 291 | 277 |
| Oscillation amplitude 2 | 265 | 311 | 253 | 250 |

Le résidu a une utilité locale pour oscillations et variance, mais efface en partie niveau et pente. Le saut de niveau M−R perd 23,70 points, IC95 % [−27,60 ; −20,05] (Holm 3,62e−21), échouant le seuil de non-infériorité de −5 points. L'amélioration variance ne valide pas le seuil global. Le mode W réduit parfois les fausses alarmes mais perd des fenêtres et des détections.

Les 192 paires alias portent sur deux interprétations incompatibles: modification physique additive et variation instrumentale additive, observations identiques. Les 1 152 décisions comparées des six modes sont exactement égales; aucun estimateur construit à partir des seules observations ne distingue les deux mécanismes. Une mesure indépendante ou intervention est nécessaire.

## 5. Décision préfixée

| Porte | Résultat |
|---|---|
| G1 contrôle global et chaque famille | Échec (IID borne 12,65 %) |
| G2 avantage vs nul brut U | Échec |
| G3 avantage vs support mal apparié F | Réussite |
| G4 détection variance + calibration | Échec (G1) |
| G5 non-infériorité saut de niveau vs brut | Échec |
| G6 absence de support inventé / abstention | Réussite logicielle |
| G7 impossibilité observationnelle alias | Réussite logique |

**3/7, aucune adoption.** Recommandation : appliquer la même opération aux vrais et aux nuls sur le même support, conserver la référence C7 séparée du diagnostic C8, garder brut/tendance/résidu séparément, calibrer les multiples fenêtres au niveau trajectoire. Expérimenter la sélection du modèle nul et qualification d'un axe de façon indépendante; ne jamais transférer directement ces seuils sur des flux réels ou la référence 4. Aucune modification du monolithe; aucune preuve causale. Le tableau agrégé ne pondère pas des ancres incommensurables, il résume des décisions de groupes à composition fixée.

## 6. Reproductibilité

2 880 groupes réservés (960 nuls, 1 920 avec alternative), 17 280 décisions, 192 alias et 144 comparaisons du moteur sur la réserve. Les données synthétiques sont régénérables par SeedSequence ; les résultats par groupe sont conservés. Quatre JSON DEV, CAL, HELD et résumé reproduits à l'octet près dans deux dossiers, même environnement; aucune portabilité bit-à-bit inter-architectures revendiquée. L'audit arithmétique indépendant audit_b.py a vérifié 124 776 assertions sur empreintes, rangs, cohérence des premières alertes, comptes, contrastes et portes. L'audit n'établit pas de vérité physique ni ne réestime indépendamment chaque bootstrap.
