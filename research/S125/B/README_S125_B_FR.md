# S125-B — Quand un repère est-il utile ?
## Verdict
Un repère ne doit pas être soustrait automatiquement. Le coût de bruit de la référence, sa cadence, son orientation et la question physique posée décident de son utilité. La porte probabiliste prudente bat la répétition seule en situation nominale, mais ne dépasse pas la règle fixe calibrée à l'avance. Monte Carlo ne fournit pas de gain confirmatoire supplémentaire. Aucune identification causale automatique, aucune validation de la référence 4, aucune modification du monolithe.

## 1. Identité conditionnelle et seuil
Soit X=P+I+e, P=S+C, I dérive instrumentale, C mouvement collectif réel, S mouvement intrinsèque relativement au collectif. Toutes les contributions sont supposées centrées et indépendantes dans ce calcul. À coût de deux lectures, comparer la moyenne de deux répétitions et la soustraction d'un repère stationnaire A=I+e_A. Pour P, les erreurs quadratiques espérées sont respectivement v_I+v_X/2 et v_X+v_A. Le repère est meilleur si et seulement si
**v_I > v_X/2 + v_A**.
Un repère comobile B=C+I+e_B supprime C, ce qui augmente la MSE de P de v_C, mais ne la pénalise pas pour S. Un repère retardé de corrélation r avec I coûte v_X+v_L+2v_I(1-r) : utile seulement si v_I(2r−1)>v_X/2+v_L. Si r≤1/2, aucun bénéfice dans ce modèle. Un biais constant ajoute son carré au risque; une orientation inversée augmente le résidu de dérive. Pour des dépendances entre erreurs, l'identité de covariance complète remplace cette formule simple. Une covariance observée n'est pas une intervention.

Le banc rationnel indépendant énumère 243 cas, cinq variances carrées entières, ainsi que les signes des six contributions; les cinq risques analytiques et le seuil concordent exactement dans tous les cas. Le test ne donne pas une probabilité universelle d'utilité.

## 2. Protocole et sélection
Les paramètres, comparateurs, stress, seuils et graines sont figés dans PROTOCOL_S125_B_FR.md (empreinte séparée, avant calcul). 80 groupes DEV, 80 CAL, 600 HELD (120 par condition). Trois échelles h=1,4,16; deux questions P et S; neuf politiques; 32 400 décisions réservées. Chaque groupe reçoit 36 étalons de pré-fenêtre indépendants de sa fenêtre cible avec une mesure de référence externe bruitée. Le banc est entièrement synthétique; cette qualification externe est supposée accessible et ne doit pas être considérée gratuitement disponible dans un cas réel. Le coût cible est deux acquisitions pour toutes les politiques, y compris les tentatives perdues; ce n'est pas un calcul d'énergie ni de coût d'installation. L'oracle utilise les vrais paramètres synthétiques, explicitement interdit en usage réel. Il minimise le risque espéré parmi quatre mesures, pas chaque erreur réalisée.

La règle fixe est apprise DEV par échelle/question (répéter à h1; A pour P, B pour S aux h4 et h16). La règle locale minimise la MSE pré-fenêtre directe. La porte choisit le meilleur gain apparié contre T, puis exige sa borne normale approximative unilatérale avec multiplicité Bonferroni et marge 0,01; le seuil 2,394 est légèrement supérieur au quantile normal unilatéral 1−0,025/3. Ce n'est pas une garantie distributionnelle exacte pour les pertes carrées. MC 64 bootstrap exige que le candidat de pré-fenêtre dépasse simultanément T et les autres références par une marge de 0,01 dans plus de 97,5% des rééchantillonnages; cette fréquence discrète n'est pas une probabilité de causalité. Aucun candidat opérationnel n'exploite la vérité cachée de HELD. Comme la pré-fenêtre ne voit pas certains changements de la fenêtre cible, le transfert est un test volontairement défavorable.

Les intervalles utilisent une calibration conformale séparée (80 groupes CAL nominaux, rang 77/80) par échelle/question/politique. Leur garantie marginale de 95% vaut seulement pour des points exchangeables sur le support nominal. G3 mesure la couverture agrégée nominale, et non une couverture simultanée des trois échelles ou deux questions. Le signe est abstenu si l'intervalle contient zéro.

## 3. Résultats
MSE agrégées sur les trois échelles (plus petit = meilleur).

| Question/condition | Répétition T | Fixe appris | Local | Porte prudente | MC | Oracle |
|---|---:|---:|---:|---:|---:|---:|
| P nominal |3,088|1,057|1,050|1,243|1,276|1,014|
| S nominal |4,817|1,161|1,088|1,326|1,512|1,191|
| P transfert bruit/cadence |3,497|2,492|2,510|2,251|2,177|2,212|
| S transfert |4,796|1,875|1,922|1,889|2,062|1,727|
| P commun réel accru |3,536|1,124|1,226|1,267|1,365|1,139|
| S commun réel accru |14,178|1,495|1,748|2,789|3,227|1,266|
| P orientation/biais cachés |2,568|11,910|11,137|8,182|7,217|2,568|
| S orientation/biais cachés |4,409|11,919|12,084|9,448|10,080|4,409|
| P attrition |3,077|1,888|1,860|1,999|1,948|1,853|
| S attrition |4,330|2,731|2,735|2,694|2,770|2,729|

La porte réduit la MSE de T de 59,8% (P) et 72,5% (S), mais le fixe est meilleur. Gain absolu fixe→porte P −0,1853 (IC95% bootstrap apparié [−0,3518;−0,0121]), S −0,1652 [−0,3694;0,0193]. Gain porte→MC P −0,0338 [−0,1282;0,0626], S −0,1856 [−0,3886;−0,0191]. G1 et G2 échouent. Local vs fixe S présente un gain ponctuel 6,3% mais son IC inclut zéro; aucun gain primaire indépendant. G3 passe pour la porte : couverture P 95,6%, S 95,8% nominales. En biais caché, 79,4% et 75,0%, et 22 et 33 erreurs de signe respectivement sur 360 décisions par question. Le nombre de faux signes n'est pas un taux conditionnel de fausse découverte; le dénominateur des signes émis est 360 moins les abstentions. L'oracle a lui aussi des intervalles non transférables puisqu'ils restent ceux de CAL nominal. En transfert, sa MSE réalisée peut être dépassée par une autre règle sur un nombre fini de tirages, sans contredire sa définition en espérance.

## 4. Quand et pourquoi
* Petite fenêtre: bruit de lecture dominant, avantage fréquent de répéter. Grande fenêtre: dérive persistante dominante; un repère indépendant gagne. Le seuil de risque fournit une raison explicite, pas seulement un score.
* Pour un déplacement physique collectif P, enlever le repère comobile efface précisément une partie du signal; pour S ce même retrait peut être approprié. Déclarer la question avant acquisition.
* Une cadence qui décorrèle le repère détruit sa capacité de compensation; une indépendance dans la chaîne de mesure est distincte de l'indépendance statistique du signal. Contrôler orientation, synchronisation, stabilité et covariance hors fenêtre.
* L'incertitude du choix local peut être trop grande: la porte se replie sur T plus souvent que la règle fixe qualifiée. Les 88/360 choix MC de repère P nominal et 139/360 S nominal sont une perte de puissance, pas la preuve que le MC est toujours mauvais.
* Le changement caché d'orientation/biais peut faire perdre toute validité aux risques de pré-fenêtre. Les intervalles nominaux ne constituent pas une protection automatique. En C8–C10, préférer une qualification indépendante de la chaîne à une déclaration de confiance; enregistrer la raison de non-transfert et s'abstenir lorsque la validité de calibration ne peut être établie.
* Causalité : l'interprétation «soustraction du signal collectif» repose sur le modèle synthétique déclaré où C est réel et I est instrumental. Le choix et les métriques sont observationnels. Aucune méthode ici ne découvre indépendamment la causalité d'un repère à partir des seules mesures; des modèles observationnellement équivalents restent possibles. Le repère retardé est une acquisition antérieure; aucune information future dans les décisions opérationnelles.

## 5. Reproduction
Python 3 + NumPy. Depuis le kit public : `python run.py --out replay` puis `python audit.py replay audit_replay.json`. Comparer replay/results.json à results.json. Les trois sorties du banc principal (résultats, ledger, entrées de calibration) ont été reproduites octet pour octet. Audit indépendant: 328 089 assertions, 360 cellules agrégées, 243 grilles rationnelles. Les sorties détaillées sont synthétiques, conservées en sauvegarde privée; aucune donnée tierce ni individuelle. Le code source du moteur n'est pas modifié ni requis dans cette expérience de qualification mathématique.
