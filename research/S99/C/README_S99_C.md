# S99-C — 29 estimateurs sur des chaînes Ising indépendantes

**Conclusion : aucune des six portes conjointes préenregistrées n'est satisfaite.** Une amélioration locale très intéressante de Ridge avec les 29 champs sur deux répétitions Monte Carlo de la réserve n'est pas reproduite par ExtraTrees. Aucune preuve de classement des régimes, de la référence quatre, de prédiction physique ou de causalité.

## Contrat

Cette campagne réutilise exclusivement les chaînes de simulation **nouvelles** de S99-A (Ising ferromagnétique périodique D=2,3,4,5; trois rapports à βc: 0,97/1/1,03; 16 tailles dimensionnées, 48 cellules). Les deux petites tailles de chaque D sont DEV, la troisième CAL et la plus grande HELD. Pour chaque cellule, C0 produit les 29 champs à trois préfixes de 64/128/256 observations sur E (énergie par spin), M (aimantation par spin), S_kmin (structure facteur du mode minimal). Une **autre chaîne**, C2, fournit la cible à 1024 observations. En HELD on répète C1→C3. Valeurs g4 calculées séparément, positives, avec χ=L^D〈M²〉, U=1−〈M⁴〉/(3〈M²〉²), ξ_L=√(χ/〈S_kmin〉−1)/(2 sin π/L), g4=3(L/ξ_L)^D U. Cible = ln(g4) strictement qualifiée et ESS minimale 30 sur les trois témoins par S99-A. La symétrie de champ nul est postulée par le modèle. Les chaînes de Markov et leurs observations imbriquées ne sont pas des mesures indépendantes de la physique; la réplication C1→C3 n'est pas un deuxième domaine. D spatial et L physique déclarés dans le modèle; l'horloge de quatre retournements de grappes Wolff par observation ne mesure pas un temps du matériau (ni un Lyapunov physique). La quantité g4 est une convention à taille finie et non T_log.

Le gel R0 est conservé, amendement R1 inscrit avant lecture de valeurs DEV/CAL/HELD pour reprendre le qualifier ESS et les empreintes de chaînes de S99-A. Les 36 cellules DEV/CAL, 24 couples HELD (12 conditions × deux réplications) donnent 60 profils × 3 flux × 3 fenêtres = **540 batteries F3, 15 660 champs**. 24/24 DEV, 12/12 CAL, 10/12 HELD0 et 10/12 HELD1 cibles de chaînes admissibles. D4 et D5, régime chaud, refusés dans les deux répétitions pour couplage non positif/non estimable et/ou ESS. Aucun ajustement de porte. Qualification de cellule S99-A conservée séparément (notamment CAL 11/12) pour éviter une sélection associant les deux chaînes d'un couple.

## Comparaison predictive, exclusivement descriptive

Le comparateur BASE est fort : D, L, log L, rapport β/βc, moments bruts par fenêtre, facteurs de structure, corrélations contemporaines, g4 à partir des données du préfixe lorsqu'estimable, témoins C1/C4. La régression Ridge et ExtraTrees utilisent l'imputation apprise sur DEV + indicateurs explicites des champs manquants; ces imputation ne remplacent jamais les sorties métrologiques, intégralement conservées. META contient seulement les métadonnées physiques. C1/C4 donnent des proxies bruts, non verdicts de confinement ou ralentissement. C2/C3/C5/C6 correspondent aux groupes H8 de champs historiques; C7 et C8 restent transversales. BASE+SIGN utilise deltas et signes par champ entre fenêtres et les 29 valeurs; aucune moyenne inter-estimateurs. Le log-g4 cible n'est pas fourni au modèle et provient de C2/C3. Les champs de chaque famille entrent sous forme de variables individuelles.

MAE log(g4) (plus faible est mieux), 6 chiffres maximum ci-dessous :

| modèle | CAL Ridge | CAL ET | HELD0 Ridge | HELD0 ET | HELD1 Ridge | HELD1 ET |
|---|---:|---:|---:|---:|---:|---:|
| META |1,07410|1,05311|1,28437|1,17051|1,36659|1,26578|
| BASE |0,559917|1,00861|0,960068|1,12742|1,13029|1,07996|
| META+C1 |1,01120|1,11228|1,01778|1,32290|0,960229|1,28820|
| META+C4 |0,822226|1,15783|2,22185|1,32837|2,37818|1,30095|
| BASE+C2 |0,531034|1,07145|0,835903|1,28188|0,819531|1,23440|
| BASE+C3 |0,520508|1,02295|0,835764|1,19552|0,827675|1,13797|
| BASE+C5 |0,527266|1,10701|0,592730|1,20839|0,873595|1,15113|
| BASE+C6 |0,607956|1,13148|0,611626|1,28525|0,760681|1,28509|
| BASE+29 |0,697745|1,05026|0,425706|1,12292|0,213337|1,16217|
| BASE+SIGN |0,847445|1,12916|0,771749|1,24472|0,688235|1,23823|

BASE+C1 et BASE+C4 sont exactement BASE (ces variables y figurent déjà). Gain Ridge avec BASE+29 important sur HELD0 (55,66 %, IC99 de gain absolu [−0,33548;1,78279]), HELD1 (81,13 %, IC99 [0,08684;2,19838]); CAL se détériore de 24,62 %. ExtraTrees HELD0 ne gagne que 0,40 % et HELD1 se détériore de 7,61 %. BASE+SIGN est inférieur à BASE+29 en Ridge sur les deux HELD, et inférieur à BASE en ExtraTrees. C2 Ridge HELD1 a un gain local +27,49 %, mais ET HELD1 est inférieur et HELD0 IC99 traversant zéro. Aucune famille n'a de preuve d'apport reproduit par les deux modèles et chaînes selon le protocole. Les IC99 sont des bootstraps exploratoires par cellule, avec D et états partagés, très petit effectif et aucun contrôle global confirmatoire. Comparaison à couverture 10/12, cibles non estimables jamais remplacées; pas de risque certifié. Les plus grandes tailles sont en dehors de l'enveloppe de tailles DEV **conditionnée à D**. Ces prédictions sont des extrapolations et ne peuvent en aucun cas justifier un moteur physique opérationnel. Le gain Ridge est un candidat futur à tester sur de nouvelles réalisations et tailles préfixées; le CAL négatif et ET négatif doivent rester visibles.

## Atlas de signes, échelles et interaction sans moyenne dimensionnelle

Tous les deltas signés entre préfixes et tailles physiques adjacentes sont consignés, les catégories séparées. Chaque changement de L relie deux systèmes de même D et même température relative mais deux chaînes indépendantes (aucun sens temporel du système). Dans 9 396 entrées de l'atlas L, la tranche CAL→HELD compte **32 621 paires descriptives de champs non nuls comparables dans un même flux/fenêtre**, dont 16 214 de signes opposés. Les signes de deltas des champs concordent avec le signe du changement de ln(g4) d'une autre chaîne dans 1 126/2 256 cas comparables (49,91 %). Ces proportions sont des comptages conditionnels, sans indépendance des paires ni signification statistique d'une valeur près de 50 %. Un accord de signe ne constitue pas un test directionnel calibré. Aucune cascade, interaction causale ni crise physique n'est inférée. Les résultats par champ et famille, et valeurs brutes, sont accessibles; ne pas les moyenner.

## C7/C8 : robustesse observationnelle et limites de l'horloge Wolff

- C7 : 76/76 IAAFT (19 sur les 4 signaux M macro des cellules critiques HELD) satisfont le critère **numérique** de marginale exacte et erreur spectrale relative déclarée ≤0,1. La distribution de rang descriptive par champ est dans AUDIT.json. Conservations marginales/spectrales ne font pas un nul physique du modèle et ne garantissent pas l'exchangeabilité de ce processus discret de grappes; pas de déclaration significative confirmatoire, pas de correction multiple opportuniste.
- C8 : 4 gaps (un par D) refusés sur les 29 champs. La permutation (ordre retiré) change 99/108 champs numériques communs; décimation sans anti-alias change 101/108 (dt 4→8 grappes, n 256→128); quantification à 0,05 change 99/108; inversion de signe change 8/108. Ce sont des réponses d'instrument, non une nouvelle phase; la décimation n'égalise pas le nombre de points. Il ne s'agit donc pas de sensibilité physique intrinsèque.
- 12 batteries natives additionnelles (3 fenêtres ×4 cellules M critiques HELD); on compare F3 et native séparément. À 256 points : 26 noms numériques disponibles sur les deux dans chaque D; seulement 23 par D ont le même type/label et unité. Même parmi elles, égalité numérique exacte n'est rencontrée que pour 5/23, 7/23, 5/23 et 6/23 respectivement. Nom commun ou unité ne prouve pas estimand identique. Ne pas mélanger les moteurs.

## Reproduction et limite

Nécessite les 192 chaînes synthétiques S99-A, son PLAN et summaries/aggregates par split, ainsi que la V3.4.2 exacte SHA-256 950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06. Exécuter depuis le même arbre (s99/C, s99/A/raw et s95/root/deliver au chemin relatif). Les empreintes de source sont vérifiées pour chaque chaîne. Protocole R0 et R1 préservés; toutes les sorties de HELD et atlas/rejets sont disponibles, et auditées séparément. Monolithe original intact. Aucune affirmation de loi physique universelle ni adoption.

### Contrôles indépendants et livrables

19 706 assertions de l'audit réussies; 7 sorties HELD et atlas/predictions sont identiques à l'octet près entre 3 et 2 workers (HELD0, HELD1, SPECIAL, RESULTS, PRED, ATLAS, PHYSICAL_SCALE_ATLAS). Les 2 621 comparaisons de signe non nul du même champ à travers les trois flux, sur CAL→HELD, ont 1 226 oppositions. Les observés hors étendue numérique de 19 IAAFT admissibles, par D2/3/4/5, sont 9/27, 6/27, 14/27, 17/27. Ne pas compter ces proportions comme des découvertes indépendantes ou des rejets physiques.

Depuis s99/C, avec les dépendances de V3.4.2 (NumPy, SciPy, scikit-learn) :
```bash
sha256sum -c PRE_EXECUTION.sha256
sha256sum -c FREEZE.sha256
python run.py preheld --workers 2
python run.py held --workers 3
python run.py replay --workers 2
python audit.py
sha256sum -c HELD_ORIGINAL.sha256
```
Le re-calcul peut écraser les copies produites; reproduire dans un nouveau dossier à disposition de la même arborescence. Le dépôt de recherche ne doit pas être modifié. Descriptif, sans données privées.
