# S36-A : carte exacte des explications compatibles
Quatre états P/I, quatre contextes de mesure, hypothèses de calibration distinctes. Cette énumération est une construction mathématique, non une observation physique ni un test du monolithe.
Le critère MAP force un état, le seuil nominal retourne un singleton si p≥.9 sinon quatre états, l'ensemble crédible nominal atteint une masse conditionnelle de .95 en conservant les ex æquo. L'union de tels ensembles est couverte conditionnellement à chaque modèle inclus, mais non à tout mécanisme réel. Avec bruit non nul, le support logique est souvent constitué des quatre hypothèses; il ne faut pas confondre support et probabilité.
 
| Scénario | Exclusion MAP | Exclusion confiance | Exclusion crédible | Exclusion union 2 | Cardinal moyen union 2 |
|---|---:|---:|---:|---:|---:|
| Nominal | 47,44% | 2,44% | 2,56% | 0% | 4 |
| Dégradé | 60,94% | 10,94% | 14,06% | 0% | 4 |
| Inversion 1 | 68,81% | 23,81% | 3,69% | 0% | 4 |
| Inversion 2 réservée | 69,94% | 24,94% | 25,06% | 0% | 4 |
| Hors modèle réservé | 72,94% | 32,44% | 32,56% | 10% | 3,6 |
 
Sous double inversion, le seuil nominal sélectionne 25% des cas mais se trompe parmi ces singletons dans 99,75% des cas, contre 9,75% en nominal. L'union protège l'inclusion mais n'identifie aucun état seul, car le modèle dégradé exige les quatre hypothèses. Le symbole X représente une observation absente de tous les modèles : ensemble vide, aucune explication validée, différent d'une bonne abstention avec plusieurs hypothèses; 10% des observations hors modèle sont signalées X. Les autres peuvent être hors famille sans que le système puisse le détecter, car elles appartiennent au support observé.
 
Le contre-exemple arithmétique 95% de groupe facile et 5% de groupe rare montre qu'une erreur globale de 5% est compatible avec 100% d'erreur dans le groupe rare. Il ne s'agit pas d'une garantie de méthode conforme; une couverture marginale ne garantit pas la couverture conditionnelle.
 
94 vérifications conditionnelles de masse et d'ambiguïté. Rejeu exact : python run.py > /tmp/rejeu.json ; cmp results.json /tmp/rejeu.json. Gel enregistré avant calcul. Aucune adoption.

## A2 – intervalle de calibration certifié dans un contexte
Complément déclaré après A1. Lorsque l'erreur indépendante de chacun des deux capteurs est supposée connue dans [.01,.02], la probabilité de l'état observé est au moins .9604. Le singleton est donc valide à 95% sous ces hypothèses; couverture 100% dans le contexte complémentaire, 25% globalement. Taux d'exclusion du contexte : 1,99% à .01, 3,96% à .02; à .03 (hors domaine), 5,91%. Inversion d'un capteur non prévue : 99,01% d'exclusion contextuelle. La qualification repose sur une calibration externe correcte, pas sur la confiance du modèle elle-même. Le calcul est exact et reproduit.

## A3 – compatibilité logique sous erreurs bornées
Complément analytique séparé, gel avant calcul, 1 628 vérifications de monotonie et inclusion. Pour une mesure complémentaire parfaite, les quatre mécanismes sont identifiés; avec copie parfaite, deux états sur quatre restent confondus (couverture singleton 50%). Avec bruit entier borné b=1, contrat correct B=1, complément : aucune exclusion et 55,56% de singletons; copie : aucune exclusion et 44,44% de singletons. Élargir B à 2, avec bruit b=1, fait tomber la couverture complémentaire à 22,22% mais garde la garantie logique. Sous bruit réel b=2 et B=1, 64% exclusions, 38% vides, 52,38% erreur parmi les singletons. Inverser la mesure complémentaire sous b=B=1 donne 66,67% exclusions, 22,22% vides, et 75% d'erreurs parmi les singletons. Le contrat peut donc signaler certaines incompatibilités, mais une hypothèse compatible n'est pas nécessairement vraie sous mauvaise spécification. Rejeu exact.
