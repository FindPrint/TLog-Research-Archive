# F25-S60 — Refonte technique, couplage physique et audit numérique

## Statut et périmètre
Une nouvelle candidate logicielle moderne **V3.2.2** est proposée, sans changer la théorie originale ni les algorithmes scientifiques. Trois ensembles : source unique active, archive historique indépendante et campagnes séparées. Les corrections numériques de S60-M/N sont étudiées dans des candidats isolés, non incorporés sans parité et validation suffisantes. Une candidate logicielle n'est pas un détecteur de régime validé.

## T — Lisibilité, architecture et JSON
| Mesure | V3.2.1 | V3.2.2 |
|---|---:|---:|
| Octets | 1 311 010 | 725 797 |
| Lignes | 25 047 | 19 475 |
| Tokens point-virgule | 483 | 0 |
| Lignes >120 caractères | 753 | 168 |
| Longueur maximale | 2 276 | 447 |

La fermeture historique de 322 cellules et le Monte Carlo propre à V6.2 ne sont plus embarqués. L'original V3.2.1 exact est conservé à son emplacement historique et dans une archive autonome distincte. Les modes modernes natifs et F3 sont maintenus (conventions, supports et estimands distincts; ils ne sont pas arbitrairement fusionnés). Les options historiques --pipeline et --input-policy legacy donnent un refus explicite et une migration vers l'archive. Les traces humaines vont sur stderr, et les documents JSON ne contiennent plus de préfixe textuel.

Le candidat SHA-256 0f1f7248aca79b75fc073f31088e861f8ae20a8568a38c63a0ac3a16d40abb50 est identique avant et après l'incident cloud. Tests effectivement rejoués : **132/132** tests actifs (49 natifs, 24 rapides, 9 F3, 50 extensions), 14/14 contrôles CLI, 135/135 comparaisons de parité. Trois tests de l'ancien moteur sont archivés et explicitement non exécutés (pas de faux succès); un garde d'absence du moteur est ajouté. Les deux textes théoriques sont identiques à l'octet près. Voir les rapports T et V.

## V — Audit indépendant de parité et refus
Deux fois 32 routes CLI en mode court, 23 contrôles de sécurité par version, 290 valeurs brutes et 290 enregistrements qualifiés exactement identiques. F3 complet (1 607 884 octets) est exact, les différences modernes restantes se limitent aux versions et temps d'exécution explicitement exclus. Les 13 différences sont les retraits historiques documentés. 23 routes JSON stdout et une route JSON fichier modernes valides; le défaut du stdout unifié est reproduit sur le parent et corrigé sur la candidate. L'exécution intégrale sous le délai du harnais indépendant n'est pas attestée; elle est attestée séparément par T. Pas de comparaison numérique forcée entre estimateurs distincts.

## P — Flot d'un couplage physique
48 groupes Ising 3D et 4D, deux chaînes de référence indépendantes et une troisième chaîne de mesure distincte pour prédiction. Longueur de corrélation de second moment mesurée par les modes Fourier, g_R = −χ4/(χ2² ξ^D), moments connectés; le rapport z=L/ξ est contrôlé avant interprétation. Les 48 références sont qualifiées et résolues, 8/8 contrôles exacts sur petits réseaux. 192 batteries,160 modèles,7680 prédictions,624 contrôles de traces. Le banc n'utilise pas TLog pour définir sa vérité.

| Dimension et split | g_R petites → grandes tailles | pente log | IC 95% |
|---|---:|---:|---:|
| 4D DEV L8→10 | 13,365 → 11,598 | −0,6357 | [−1,4351; +0,00073] |
| 4D HELD L12→16 | 11,806 → 10,448 | −0,4247 | [−1,0129; +0,1642] |
| 3D DEV | 9,409 → 9,273 | −0,0651 | [−0,421; +0,279] |
| 3D HELD | 8,768 → 9,240 | +0,0757 | [−0,026; +0,169] |

Tendance 4D compatible avec la marginalité mais intervalles incluant zéro, critères stricts non satisfaits et non preuve asymptotique. Un seul des quatre tests prédictifs passe : Ridge +29 améliore une baseline faible (MAE38,81 →18,79) mais le simple calcul physique direct vaut 3,96 et ExtraTrees avec observables physiques seul 1,795 (meilleur). ET+29 2,004; T4 dégrade ET1,908→2,018; T2 fait mieux que T4 en Ridge. Aucun avantage spécifique de TLog, ni nouvelle phase. Source primaire [U. Wolff, arXiv:0902.3100](https://arxiv.org/abs/0902.3100) et définitions en archive P.

## Reprise
L'environnement a redémarré pendant S60, entraînant la perte de fichiers non transférés. Parent source restauré exactement depuis S59 public ; V3.2.2 reconstruite à l'identique. P : sept empreintes pré-gel exactes; le JSON DEV reproduit exactement son SHA historique, comprenant les empreintes de traces. HELD a été recalculé aux mêmes graines sans modification des critères; les anciens fichiers HELD ne sont pas prétendus récupérés. V : protocole identique; harnais reconstruit de hash différent, ancienne preuve brute non récupérée, nouveau rejeu documenté. Les preuves finales sont celles des nouveaux calculs. Sauvegarde privée intermédiaire distincte et vérifiée.

## Limites de l'outil
Le refactor laisse volontairement intacts la calibration, les estimateurs et les poids. La robustesse numérique et temporelle étudiée en M/N n'est pas une validation de causalité. Aucun changement de formule, aucune nouvelle classe physique, aucun changement des textes théoriques.

## M — Fenêtre de Theiler et invariance du support prospectif

144 groupes, 576 géométries, 1824 substituts par modèle ou permutation, 14368 assertions, 12/12 rejeux de groupes exacts. Les méthodes native et F3 ont des conventions distinctes : F3 TwoNN/Levina–Bickel exclut déjà une petite fenêtre de Theiler; les versions natives ne le font pas. La critique est donc partiellement confirmée.

- Theiler : voisinages temporels autour du premier voisin représentent 57,61% sur OU lent, 46,39% sur sinus, 4,08% sur IID. La fenêtre physique améliore Levina–Bickel natif sur OU lent (MAE 0,77095→0,61461), mais détériore F3 LB (0,55877→0,70574) et TwoNN F3 (0,42285→0,74784). Seuls 2/20 critères dimensionnels et 0/6 d'entropie passent. Pas de réglage universel.
- Modèle nul : permutation donne 16/16 rejets erronés sur OU lent stationnaire, indépendamment de l'exclusion temporelle. Nul exact OU : LB 1/16 ; SampleEn 1/16 sans exclusion et 0/16 avec la fenêtre. Le choix du nul doit dépendre de la question testée, non de la seule présence d'une fenêtre.
- Préfixe fixé : native SampleEn 384/480 comparaisons identiques, 96 suffixes extrêmes (1e18) entraînent un zéro artificiel par garde de résolution; les quatre suffixes ordinaires n'affectent pas la valeur car l'affine commune s'annule en arithmétique exacte. F3 SampleEn observe la série entière et change comme prévu : le scope rétrospectif n'est pas un défaut en soi. Croissance native 406/480 changements (96 disponibilités), F3 404/480 (96 disponibilités). Les versions calculées seulement sur préfixe fixé sont toutes invariantes sur les 480 comparaisons HELD de chacune des quatre méthodes. Ce contrat ne prouve pas une causalité physique.
- Les gardes W=0 sont en parité avec historique, et W excessif provoque les refus attendus. Recommandation : canal prospectif où le cutoff précède toute normalisation, estimation de délai et sélection de fenêtre; Theiler explicite optionnelle avec qualification par domaine, non imposée à tous.

## N — Cohen-d, variance intra-niveau, pondérations et ruptures courtes

**Défaut numérique démontré.** Sur DEV 80 points, ajouter 1e8 à un bruit d'écart-type 0,01 déplace le seuil historique de 41 à 58 malgré le même phénomène. L'oracle Decimal à 80 chiffres sur les valeurs flottantes reçues conserve 41. Le score interne maximal 0,01352 contredit la mesure directe au même split 1,07064. Une méthode centrée en deux passes reproduit l'oracle. Sur **62 208 cellules réservées** (20 736 globales, 20 736 locales régularisées, 20 736 locales sans plancher), erreur normalisée maximale 2,19e−15, zéro faux zéro et zéro inversion de signe. Le natif produit 1620 faux zéros globaux, 4556 locaux sans plancher, 88 locaux régularisés, erreur maximale 14,246 au régime local régularisé. Soustraire une seule origine globale ne suffit pas dans les fenêtres très éloignées. 11/12 scans changent de seuil face au calcul stable.

Sur 576 groupes nuls réservés, le scan local historique déclenche 576/576 fausses alertes après offset; la variante stable en déclenche 6/576, profil identique au témoin sans offset. MAIS elle ne localise aucune des 576 ruptures alternatives. Le global stable détecte 4/144 sauts forts et manque sauts faibles, ruptures de variance et impulsions, 12/144 faux positifs sous dérive sigmoïde. CUSUM et partition optimale au coût SSE ont aussi une faible puissance avec les témoins de dérive. **0/18 portes B**. La stabilité numérique est une nécessité logicielle, pas un gain scientifique automatique. Coût de la version de référence deux passes à n=1000 ~0,28s vs historique ~0,00025s; une optimisation centrale stable devra être validée séparément. Une API candidate externe distingue vrai zéro, variance non estimable, support faible et plancher; 26/26 tests portables, aucune intégration à V3.2.2.

### Variance intra-niveau : information observée, pas nouvel estimateur de dimension
Sur 1920 groupes de ce banc, le modèle de moyennes ne reconnaît aucun des 160 changements de variance à n48 et n96; exploiter la variance intra-niveau en reconnaît 157/160 et 160/160, mais 12/160 faux positifs IID à n48. La fusion calibrée moyenne + variance reconnaît 153/160 changements de variance et 130/160 sauts de niveau à n48 (maximum 6/160 faux positifs), 160/160 et 158/160 à n96 (maximum 5/160). Sur témoins à moyenne exactement nulle, la variance conserve de l'information que la moyenne détruit. C'est une démonstration contrôlée de perte d'information par agrégation, pas une phase physique ni une validation d'une méthode plus complexe sur de nouvelles données réelles.

Les poids de résultante ne sont pas des probabilités calibrées. Sur 192 combinaisons, 58 sont indéterminées, dont 18 malgré une autre ancre qualifiée. Il faut comptabiliser la couverture et distinguer non-estimable, non-convergence et non-détection plutôt que forcer le verdict. 13/13 résultats de N sont reproduits octet par octet.

## Décision et proposition
**V3.2.2** peut servir de nouvelle candidate de travail moderne : refactor architectural et de sérialisation vérifié, théorie préservée, archive legacy séparée, aucun changement d'estimateur. Les limitations M/N restent documentées et les solutions candidates sont dans les expériences, non montées dans les fonctions générales. Priorité à une révision numérique distincte qui remplace le calcul de variance instable par une méthode à moments centrés, testée contre oracle sur tout scan et substituts et à coût acceptable, qualifie la provenance du support prospectif et teste Theiler comme paramètre déclaré. Répliquer le gain intra-niveau contre des comparateurs à complexité égale et des nuls de dérive, sans promettre de gain sur tous les systèmes. Enfin, mesurer le flot g_R à des tailles physiques plus éloignées et précision accrue avec réplicats indépendants; tester la stabilité des pentes entre domaines d'universalité. Aucun nouveau régime ni loi universelle démontré à ce stade.
