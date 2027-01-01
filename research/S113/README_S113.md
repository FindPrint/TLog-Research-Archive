# S113 — Prévision d'une usure physique mesurée
**Statut : pilote réel interne, non-confirmation de l'incrément TLog.** V3.5.0 inchangée. La question n'est pas de reconstruire une dimension spatiale ou de certifier un régime mais de savoir si les signatures de mesures apportent une prédiction additionnelle.
 
## Source et protocole
NASA/UC Berkeley, Milling Wear (Agogino et Goebel, 2007), [catalogue officiel](https://data.nasa.gov/dataset/milling-wear), [provenance](SOURCES.md). Les 16 expériences correspondent à huit recettes répétées avec un second ensemble d'inserts ; même machine, pas de validation externe. Les six variables du MAT sont des signaux instrumentaux ; l'acoustique et la vibration sont des enveloppes RMS, non les signaux haute fréquence bruts. VB est l'usure du flanc mesurée au microscope après certaines coupes. La cible est la variation de VB de la coupe courante à la suivante, après observation de VB courante. La durée ou le signal de la coupe suivante ne servent jamais de prédicteur. Pas d'interpolation de l'usure manquante, pas de réinterprétation forcée des diminutions.
 
Le [contrat gelé](CONTRAT_S113_FR.md) a fixé les cas 1–8 DEV et 9–16 HELD avant lecture des valeurs cibles. 167 acquisitions, 166 de longueur et finitude qualifiées, 115 transitions admissibles (51 DEV, 64 HELD), 7 cas DEV et 8 cas HELD ; cas 6 singleton, cas 12 coupe 1 de longueur non standard, cas 15 condition sans paire DEV éligible. Les fenêtres de 128, 256 et 512 points se terminent au même indice 4500 (exclus) ; à 250 Hz elles mesurent 0,512/1,024/2,048 s. Elles ne permettent pas de déduire un retard causal. On ne certifie pas que toutes les fenêtres couvrent une même phase de coupe. Les cas, non les fenêtres, sont unités statistiques. 
 
127 coupes courantes ou antérieures, 2 286 batteries et 66 294 valeurs/états ; C1/C4 résumés simples séparés des quatre classes historiques d'estimateurs C2/C3/C5/C6. 29 champs préservés, catégories et statuts séparés. C7 permutation descriptive sans échangeabilité physique garantie ; C8 résolution et support numérique descriptifs, sans calibration instrumentale absolue. Modèles figés : Ridge et ExtraTrees, transformations DEV seules, poids égaux par cas à l'entraînement et dans la MAE principale. Toutes les entrées temporelles et transversales sont fournies aux comparateurs simples comme aux modèles enrichis ; aucune moyenne de classes.
 
## Résultats principaux (MAE moyenne des MAE par cas, mm)
| Modèle | Persistance | Contexte | Résumés + relations | +29 | + signatures |
|---|---:|---:|---:|---:|---:|
| Ridge | 0,111675 | 0,044796 | **0,040833** | 0,044812 | 0,052881 |
| ExtraTrees | 0,111675 | 0,046656 | **0,043384** | 0,043444 | 0,047854 |
 
+29 vs BASE : Ridge −9,745 % de gain relatif (IC97,5 % gain absolu [−0,019020 ; +0,007211] mm), ExtraTrees −0,138 % ([−0,003326 ; +0,002697]). 5/8 cas améliorés pour chacun, mais moyenne des erreurs défavorable. 0/2 critères principaux. SIGN secondaire : −29,506 % / −10,304 % de gain relatif. Les 8 cas indépendants au sens des ensembles d'inserts restent peu nombreux ; la variance entre cas et l'absence de cohorte externe limitent la portée des IC bootstrap. Le gain des résumés sur le contexte seul est descriptif, non une validation confirmatoire.
 
Les 29 estimateurs ont aussi été testés séparément, pour chaque famille et pour chaque flux. C5 Ridge (0,038662), GraphDimension Ridge (0,037771) et InformationD1 Ridge (0,038936) présentent des gains exploratoires ; aucun n'est confirmé sur une nouvelle réserve. ExtraTrees ne réplique pas les meilleurs choix Ridge. L'AE table est le meilleur flux ajouté exploratoire ExtraTrees (0,042188), l'AE broche Ridge (0,040501), mais le comparateur utilise déjà les résumés de tous les capteurs. Impossible de conclure à une sélection causale du flux. 31 140 signes opposés, 31 268 concordants, 5 624 avec un zéro parmi les contrastes calculables en HELD ; leur existence n'établit pas de cascade. Aucune sélection de seuil ni de modèle après consultation des résultats.
 
## Limites
La mesure VB courante est supposée disponible après la coupe : ceci n'est pas la prédiction sans inspection, ni une alerte anticipée à temps de réaction démontré. Les labels manquants ou fins de série induisent une sélection des transitions observables. Les mesures d'usure sont physiquement indépendantes du calcul 29, non indépendantes de l'historique du même outil. La recette et les capteurs peuvent être confondants, la cadence de prélèvement et les transformations analogiques sont des propriétés instrumentales. Les signatures ne prouvent pas la criticité, la dimension fractale physique ni le seuil 4. Les estimateurs ne sont pas des preuves indépendantes, plusieurs sont algébriquement liés. 
 
**Conclusion :** conserver la V3.5.0 et les résultats négatifs ; aucune nouvelle fonction ni nouvelle classe adoptée. Le signal temporel et les relations transversales simples restent utiles localement. Sans test indépendant prospectif, pas d'adoption d'une ancre sélectionnée.
 
[Résultats complets agrégés](results.json) · [Qualification](qualification.json) · [Audit](audit.json) · [Archives](ASSETS.md).
 
## Vérification indépendante
5 205 assertions, 72 batteries rejouées exactement et quatre contrôles de perturbation du futur : les variables explicatives restent identiques, seule la cible change. Les deux versions intermédiaires du harnais ont échoué sur la comparaison liste/tuple puis la sérialisation d'un entier NumPy ; le code de mesure et les résultats restent inchangés, les échecs du harnais sont archivés. La permutation de l'ordre des six fenêtres DEV change 152/174 valeurs, aucun statut ; il s'agit d'un témoin de sensibilité, pas d'un nul physique validé. C8 observe 1 124 valeurs numériques FULL et 2 044 SIGN hors de l'étendue DEV, 994 et 7 936 créneaux avec dispersion DEV sous la résolution numérique ; 52 et 186 valeurs bornées par clipping. Ces décomptes sont des occurrences de créneaux dérivés, pas des groupes indépendants. Une diminution VB est conservée en DEV, aucune en HELD, un incrément nul en HELD. Le cas HELD15 hors recette DEV qualifiée reste dans la métrique principale ; le sous-ensemble de sept cas appariés est donné en audit, sans sélection de modèle.
 
![Comparaison des erreurs](comparison_mae.svg)
 
## Supplément demandé après lecture : densité spectrale croisée (CSD)
Ce volet est distinct du protocole gelé : mêmes observations, mêmes 115 transitions et mêmes comparateurs, mais réserve déjà consultée. 5 715 calculs bivariés par paire canal/échelle, 900 champs CSD par coupe, 51 441 assertions (dont conjugaison à l'inversion des flux et bornes de cohérence). Voir [protocole du supplément](CSDSUPPLEMENT_FR.md) et [résultats](csd_results.json).
 
| Modèle | BASE | BASE+29 | BASE+CSD | BASE+29+CSD | BASE+29+SIGN+CSD |
|---|---:|---:|---:|---:|---:|
| Ridge | **0,040833** | 0,044812 | 0,049643 | 0,047333 | 0,050665 |
| ExtraTrees | **0,043384** | 0,043444 | 0,050266 | 0,049272 | 0,050226 |
 
Les 29 champs surpassent la CSD dans les deux apprentissages (réduction descriptive de MAE par rapport à BASE+CSD d'environ 9,7 % et 13,6 %). Les combinaisons ne surpassent pas BASE. Ce test ne justifie ni l'élimination générale de la CSD, ni la sélection d'un modèle sur la réserve déjà vue. La CSD constitue un comparateur relationnel utile et non un nouveau mécanisme physique certifié. 
