# S104-E — Contrat numérique des échelles signées et des déclarations scalaires

**Candidature logicielle uniquement :** TLog V3.4.6-candidate-s104-scale-metrology est un seul fichier Python autonome, sans nouvelle dépendance ni nouvelle classe. Elle ne démontre ni la référence 4, ni la criticité, ni un changement de régime. La théorie originale, les 29 champs, C1–C8, les nuls, les références et les moteurs historiques sont intacts.

## Origine et périmètre

La version gelée V3.4.5 (SHA-256 `45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880`) est restée intacte.

Trois contre-exemples **logiciels** reproductibles motivent une correction minimale :

1. **Cadence entière non représentable.** Une cadence déclarée exactement `9007199254740993` (=2⁵³+1), avec axe effectivement espacé de `9007199254740992` (=2⁵³) et tolérance nulle, devenait silencieusement `9007199254740992.0` à la conversion. Le support était déclaré régulier et le proxy C4 était produit. La V3.4.6 refuse désormais ces déclarations scalaires entières non représentables (et les flottants étendus perdant leur précision), conformément au contrat vectoriel déjà en vigueur. L'axe incorrect ne passe plus. Ce contrôle commun concerne H8, le prétraitement qualifié et les déclarations de calibration optionnelles ; la précision lexicale des décimaux JSON déjà décodés en binary64 n'est toujours pas certifiée.

2. **Annulation numérique dans les logarithmes.** Pour b₀=10¹⁶, b₁=10¹⁶+100 et Q/r suivant le même rapport, V3.4.5 déclarait le chemin disponible ; son incrément de logarithme était 7,105427357601002×10⁻¹⁵ au lieu de 9,99999999999995×10⁻¹⁵ (oracle Decimal à 100 chiffres), soit −28,9457 %. Le signe était pourtant correct, donc la garde de signe existante ne suffisait pas. Dans H8 seulement, V3.4.6 calcule séparément chaque logarithme de rapport rationnel des nombres binary64 réellement décodés. Pour un rapport R proche de l'unité, le calcul utilise `log1p(float(R−1))`, à partir de la différence rationnelle exacte ; hors de ce voisinage, il utilise le rapport flottant ordinaire s'il est normal et deux logarithmes d'entiers pour les cas extrêmes. Chaque segment et le net sont calculés par leur **propre quotient**, jamais par soustraction de grands logarithmes arrondis. Le signe reste contrôlé contre les rapports rationnels. Les deux anciens logarithmes de points arrondis ne peuvent donc plus être utilisés pour reconstruire bit à bit un segment minuscule ; c'est le segment exporté qui fait foi. La fonction historique `scale_tension` et les routes historiques restent inchangées.

3. **Égalité de b à l'étendue d'axe.** Des coordonnées exactes déclarées par chaînes décimales peuvent produire une étendue rationnelle non représentable, par exemple 63/10. La V3.4.5 comparait néanmoins le nombre binary64 b=6.3 à la métadonnée arrondie 6.3 et déclarait l'égalité. Le contrat optionnel strict `observed_axis_span` refuse désormais cette égalité non démontrable (`AXIS_SPAN_NOT_EXACT_BINARY64`). L'axe de base reste qualifié si ses autres conditions sont correctes, avec indicateur explicite `duration_binary64_exact: false`. **Limite de couverture volontaire :** dans le format S94 actuel, b est un nombre JSON décodé binary64, pas une chaîne rationnelle/decimale exacte ; même une étendue décimale ordinaire comme 6.3 peut donc être refusée en mode d'égalité stricte. Ne pas contourner le refus en déclarant faussement une mesure indépendante. Si l'échelle est effectivement indépendante, `independent_declared` demeure inchangé. Un futur format explicite de b rationnel serait une évolution distincte à qualifier ; aucune extension implicite n'est faite ici.

L'information physique demeure indépendante de la précision numérique : des incréments mathématiquement représentables peuvent rester hors résolution instrumentale. C8 n'est pas une preuve de précision physique, et C7 ne calibre aucun chemin externe. Toutes les comparaisons visibles sont descriptives.

## Vérifications

- SHA-256 R2 : `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb` (996 694 octets).
- Sceau complet et 25 sections, textes théoriques et registre vérifiés.
- Test unifié : **233/233**, dont 18/18 de contrat d'échelle, 3 nouvelles vérifications intégrées. Test natif intégral R2 : **49/49** (260,02 s), soit **282/282** contrôles incorporés au total. Les anciens tests natifs restent inchangés.
- Audit indépendant : **14 669/14 669 assertions** sur résultats numériques et CLI. V3.4.6 vs Decimal 150 chiffres : 9 760 composants comparés, erreur relative maximale 2,98×10⁻¹⁶.
- Sur 1 400 chemins synthétiques déterministes, V3.4.5 qualifie 520, V3.4.6 en qualifie 1 220 (+700 nouveaux cas proches numériquement). 180 cas larges restent refusés par le contrat de représentabilité de b/b₀ ; aucun chemin précédemment disponible perdu dans ce banc **independent_declared**. Ces réalisations sont des contrôles logiciels et non des observations physiques.
- Parité exacte du rapport ordinaire (29 champs, C1–C8, C7 et Holm), ainsi que du rapport conjoint axe/cible/contrôle/flux, profils signés et Holm conjoint, hors métadonnée de version.
- Le rejeu du harnais principal est exact à l’octet près sur ses 29 fichiers (rapports numériques, sorties CLI et figures).
- Audit complémentaire C7 : **100/100 assertions**, rejeu exact à l’octet près, 25 rangs numériques disponibles sur 28 tests prévus ; 3 scénarios (trou observé, trou du nul, axe du nul incompatible) refusent tous les rangs et conservent la taille de famille. Suffixe opaque non lu et exact.
- Les refus CLI sont nommés et n'émettent pas de résultat numérique pour la déclaration invalide. L'alias `--analyze` et la route `--h8` produisent le même rapport sur le cas exact, manifeste SVG conforme au SHA-256 du JSON canonique et trois pages XML conformes.

### Structure

393 définitions de fonctions/classes de premier niveau, **387 inchangées**, six ajustées, aucune ajoutée ni supprimée : `_h8_axis_support`, `_h8_scale_contract`, `_h8_scale_selftest`, `_v33_real`, `v25_manifest`, `v30_capabilities`. La petite fonction locale de logarithme est interne au contrat existant, pas une nouvelle route. Aucun estimateur n'est modifié.

La révision R1 initiale avait déjà passé la suite unifiée ; R2 rectifie le type Python du compteur diagnostique des égalités (au lieu d'un entier NumPy), et ajoute le test intégré de refus d'égalité lorsque l'étendue a été arrondie. Le diff R1→R2 et les journaux initiaux (dont witness_candidate.txt obtenu avec R1, avant la rectification de type) sont conservés ; R1 n'est pas un nouvel outil actif. Lors du premier rejeu du harnais, la mise en place d'un répertoire de sortie neuf a provoqué un NameError (import du nom Path incorrect), avant tout calcul ; corrigé dans le harnais, conservé dans history. Aucun code scientifique n'a été retouché à cette occasion.

## Rejouer (Python ≥3.10, NumPy et SciPy)

Le générateur de candidat et les scripts attendent l'arborescence suivante : `E/` pour ces fichiers et `frozen/TLog_V3_4_5_Universel_Candidate.py` pour le parent gelé. Le parent peut être récupéré depuis sa publication S103, sans modification :

    https://github.com/FindPrint/TLog-Research-Archive/releases/download/s103-visual-multiscale-evidence/TLog_V3_4_5_Universel_Candidate.py

Vérifier les empreintes indépendantes avant exécution. L'audit ne dépend pas d'un échantillon humain ni de fichiers privés.

    python TLog_V3_4_6_Universel_Candidate.py --verify
    python TLog_V3_4_6_Universel_Candidate.py --selftest-unified
    python TLog_V3_4_6_Universel_Candidate.py --selftest
    TLOG_AUDIT_OUTPUT=nouveau_rejeu python audit.py
    TLOG_C7_OUTPUT=nouveau_c7.json python audit_c7.py

Le premier script d'audit exige un répertoire neuf ; le deuxième exige un fichier de sortie neuf (par défaut c7_results.json). Les sorties numériques sont conservées dans les fichiers de preuves, le source autonome est directement exécutable. Pour le témoin de magnitudes proches :

    python TLog_V3_4_6_Universel_Candidate.py --h8 --input scale_close.json

Le `README_FR.md` décrit des résultats de métrologie logicielle, pas une validation de la théorie physique.
