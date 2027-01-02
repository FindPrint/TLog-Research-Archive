# S127-A — Quand la marge d'incertitude qualifie réellement un catalogue
## Conclusion
Les enveloppes groupées, étalonnées sur les observations avec leurs erreurs déclarées, rendent la couverture simultanée mesurable dans le scénario nominal. Elles ne suppriment pas les ambiguïtés et ne peuvent pas corriger un biais instrumental non déclaré. Les ensembles possibles et les ensembles robustes répondent à des questions différentes et doivent rester séparés. La V3.6.3 n'est pas modifiée; les 29 estimateurs restent hors de ce banc de qualification mathématique de quatre signatures synthétiques.

## 1. Identité et hypothèses
Un prototype de classe c à étendue DEV s strictement positive et rayon calibré t définit un rectangle produit de [c_j−t s_j,c_j+t s_j]. L'observation x possède des marges u_j indépendamment déclarées. Pour chaque coordonnée disponible :
- possibilité : max(|x_j−c_j|−u_j,0) / s_j ≤ t pour toutes les coordonnées;
- robustesse : (|x_j−c_j|+u_j) / s_j ≤ t pour toutes les coordonnées, **uniquement si le support est complet**.
Conserver le premier permet de ne pas exclure prématurément; le second exige que toutes valeurs de la boîte de mesure soient compatibles avec le même rectangle. Une boîte contenue ne prouve pas l'identité physique d'une classe, surtout si les prototypes sont incomplets ou les bornes fausses. Les ensembles inconnus (aucune coordonnée) et vides (incompatibilité avec tous rectangles observés) sont distincts. Le rectangle ne suppose pas nécessairement l'indépendance probabiliste des coordonnées; il constitue une enveloppe produit déclarée. La marge est une borne de mesure dans ce montage, et non une probabilité, une variance ou un IC de d. Les 675 cas rationnels anisotropes, frontières et manquants confirment les deux identités via intersections et coins indépendants.

Pour m=80 groupes CAL et α=.1/.05, rang k=ceil((m+1)(1−α))=73/77. Une statistique de groupe est le maximum de l'écart sur les deux mondes, trois échelles et quatre coordonnées. Pour un score groupé gelé, si le groupe test et CAL sont échangeables, probabilité marginale que son score soit ≤ rang calibré est ≥k/(m+1) (73/81≈90,12%, 77/81≈95,06%). Les égalités rendent la borne conservatrice. Cette garantie ne s'applique pas au transfert ou à une sélection de données a posteriori. Aucun intervalle de confiance d'une classe physique n'en résulte.
 
## 2. Expérience
120 DEV, 80 CAL et 1 200 HELD (200 par stress), tous groupes distincts. Chaque groupe porte une paire nul M0 et perturbation M1..M4, plus M5 hors catalogue dans le stress OOD. Les quatre coordonnées signées sont synthétiques; M1/M2 présentent le même centre micro/méso et diffèrent au macro. Une erreur de groupe commune et des fluctuations individuelles sont générées. Les références r et instruments x sont deux mesures du même état synthétique z avec erreurs distinctes conditionnellement à z. Dans le nominal, leurs erreurs sont bornées par construction; dans les stress, les bornes de la chaîne peuvent être fausses ou trop larges. Le choix des hypothèses et centres dépend uniquement de références DEV; aucun latent HELD dans l'inférence. Les marges de référence et observation sont fixées par le générateur avant CAL.
Trois calibrations groupées et un témoin de pseudo-réplication :
* P : score distance du point de référence r ;
* R : score maximal de la boîte de référence r±u_ref ;
* X : score maximal de la boîte instrument x±u ;
* LINE : score X par vue/monde, sans agréger par groupe (480 lignes au lieu de 80 groupes, rang 433/480 à α=.1 ; ce n'est pas une garantie de groupe).
R et X ne certifient pas la même chose. Sous échangeabilité, R contient la boîte de référence avec probabilité de rang; si z appartient à cette boîte et à celle de x, l'intersection avec le rectangle vrai est garantie sur cet événement. X qualifie directement le score maximal de la boîte instrument dans la population nominale, donc la robustesse au sens géométrique. Si une déclaration de borne est fausse, cela ne garantit pas que la vraie quantité a été mesurée. P ne possède pas en général l'implication exacte de R sur l'intersection, car le point de référence et le point latent peuvent différer.
Les seuils α=.1 observés P=.2942006, R=.3253095, X=.4003759, LINE=.2882387. α=.05 fixé en parallèle, sans sélection HELD.

## 3. Nominal, couverture et coût de complément
Couverture ci-dessous = les **deux mondes** vrais sont dans leurs ensembles respectifs dans le groupe, non classification exacte.

| α=.1, toutes échelles | Possible /200 | Robuste /200 | Point /200 | Taille moyenne possible | Taille moyenne robuste |
|---|---:|---:|---:|---:|---:|
| P |198|123|181|1,1475|0,7650|
| R |198|154|193|1,4100|0,8675|
| X |199|191|198|2,2125|1,0950|
| LINE |198|113|180|1,1025|0,7375|

X 191/200 groupes robustes (95,5%, Wilson 95% [91,67%;97,61%]); R 198/200 possibles (99%). G1 et G2 passent. Le seuil de groupe X augmente la couverture robuste face à la pseudo-réplication, au prix de plus d'ambiguïté. La comparaison n'établit pas une garantie de couverture de lignes i.i.d. pour LINE : les lignes d'un groupe ne sont pas indépendantes.
À α=.05 X donne 200/200 possibles et 197/200 robustes (Wilson [95,68%;99,49%]), mais taille moyenne possible 2,7875 (contre 2,2125) et seulement 43/400 singletons possibles (contre 93/400). R donne 198/200 possibles, 169/200 robustes; LINE 198/200 et 159/200. Ce paramètre contrôle une incertitude, pas une propriété physique.
Avec deux premières échelles (coût déclaré 8 coordonnées par monde) X α=.1 obtient 199/200 groupes possibles et moyenne 2,6675 labels; avec macro complémentaire (12 coordonnées), toujours 199/200 et moyenne 2,2125. G4 passe. Le comparateur voisin le plus proche avec toutes coordonnées reconnaît 395/400 labels nominaux en singleton, contre 338/400 avec micro/méso; la coordonnée1 seule donne 380/400 et 286/400 respectivement. Ce comparateur forcé est plus efficace pour la tâche de classification nominale que les singletons prudents (93/400), mais ne qualifie ni incertitude, ni catalogue incomplet; l'objectif n'est pas de le cacher. Aucun CSD réel dans ce montage. Les coûts comptent des coordonnées, pas des capteurs ni le temps de lecture; les 120 groupes DEV +80 CAL à deux mondes et trois échelles et leur référence indépendante sont un coût de calibration non gratuit, commun aux règles.
 
## 4. Stress : les limites qui restent
Pour X, α=.1 toutes échelles :

| Condition | Possible groupe /200 | Robuste groupe /200 | Ensemble vide ligne /400 | Faux singleton possible /400 | Faux singleton robuste /400 |
|---|---:|---:|---:|---:|---:|
| Nominal |199|191|1|0|0|
| Régime/bruit changé |82|19|138|31|5|
| Biais caché |49|0|124|108|53|
| Marge doublée |200|149|0|0|0|
| Macro manquante |200|0|0|0|0|
| M5 hors catalogue |0|0|200|0|0|

Les 400 bornes instrumentales sont violées dans le stress biais caché; en nominal aucune. Les 53 faux singletons robustes démontrent le danger de confondre containment déclarée et vérité physique. Le groupe robuste reste 0/200, car les deux mondes appariés ne sont jamais simultanément inclus. Le nombre de faux singletons a pour dénominateur du risque conditionnel le nombre de singletons émis, et non les 400 lignes: 53 erreurs sur 57 singletons robustes émis dans ce stress. Sous régime changé les bornes restent correctes, mais le support statistique de la calibration n'est plus échangeable : 82/200 seulement possibles. La largeur seule ne suffit pas.
Marge doublée, appariement diagnostique même x : 12 800 assertions de monotonicité, ensemble possible ne décroît jamais, robuste ne croît jamais (G3). Les groupes margin-stress eux-mêmes sont indépendants du nominal; le résultat de monotonicité est le contre-factuel de marge sur les mêmes observations, pas la soustraction de proportions entre cohortes.
Macro manquante : 38/400 lignes ne portent aucune coordonnée. Pour celles-ci, tous les cinq labels restent possibles, aucune robustesse, même si le catalogue contient la vérité par construction. Leur absence de violation de borne est vacue sur les coordonnées indisponibles, pas une validation de la mesure. M5 est éloigné volontairement, 200/200 perturbations hors catalogue refusées; le nul apparié reste inclus (200/200 possibles). Ne pas extrapoler à la détection générale OOD ou à tout mécanisme inconnu.
C8 : séparer support/inobservabilité/ambiguïté et ne jamais transformer manque en zéro. C9 : vérifier par une référence indépendante la validité instrumentale, l'incertitude et les transferts, ne jamais inventer une marge des 29. C10 : mesurer une nouvelle coordonnée lorsque l'identifiabilité l'exige; ici elle réduit les ensembles sans perdre de couverture. C7 : nul apparié stipulé, pas un test indépendant de causalité. G5 est une règle de gouvernance par construction, **pas une porte scientifique passée**. Aucune causalité physique, aucune universalité de 4.

## 5. Vérification et reproduction
38 400 décisions, 1200 groupes réservés ; trois fichiers reproduits exactement. Audit indépendant 503 823 assertions dont 675 cas rationnels. CLI réelle V3.6.3 (SHA-256 cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4), 15 assertions, trois cas avec et sans class_mc : nominal possible [M0,M1] avec robuste externe [M1] mais moteur encore ambigu, manque complet tous cinq possibles et statut d'abstention, OOD aucun déclaré. Cette CLI confirme la compatibilité par intersection sans la modifier; elle **ne fournit pas** la containment robuste externe ni la garantie conformale. Aucun posterior ni effet causal.
Commandes : python run.py --out replay ; python audit.py replay audit_replay.json ; python cli_check.py --core /chemin/TLog_V3_6_3_Universel_Candidate.py --src replay --out replay. Les inputs synthétiques et ledger détaillés sont dans la sauvegarde privée. Aucune source réelle ni individuelle, aucune modification des originaux.
