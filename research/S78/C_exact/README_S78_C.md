# S78-C — Acquisition couplée et calibration indépendante

**Statut : démonstration analytique d'un modèle construit, pas validation physique ou TLog.** Protocole figé avant le calcul. Énumération rationnelle de toutes les réalisations possibles et audit indépendant par lois conditionnelles fermées. Pas de tirage de réserve ni de modèle appris.

À budget de deux lectures (un indice du contexte et une réponse), seule une excitation ET une mesure adaptées au contexte permettent une réponse informative. Les stratégies choisissent uniquement à partir de l'indice observable; jamais de la vérité latente. La réponse est binaire et bruitée à 5 % lorsque les deux choix conviennent, sinon équitable et indépendante de la cible. Le contexte est caché. Ce mécanisme a été choisi précisément pour isoler le problème de conception, il ne constitue pas une preuve de sa fréquence dans un système physique.

| Stratégie | Erreur, calibration correcte | Erreur, calibration renversée |
|---|---:|---:|
| Fixe 00 | 27,5 % | 27,5 % |
| Aléatoire sur 4 paires | 38,75 % | 38,75 % |
| Aléatoire sur 2 diagonales | 27,5 % | 27,5 % |
| Capteur seul | 29,75 % | 47,75 % |
| Excitation seule | 29,75 % | 47,75 % |
| Conjointe | 9,5 % | 45,5 % |

Précision issue de la revue indépendante : les politiques « capteur seul » et « excitation seule » du tableau sont des heuristiques réactives spécifiées, pas les optima sous ces contraintes. L'optimum limité à l'une des deux composantes est le choix fixe diagonal à 27,5 %. L'avantage exact de la stratégie conjointe correctement calibrée (9,5 %) subsiste contre cet optimum.

La perte de Brier conjointe sous calibration correcte vaut 0,085975. Les scores de confiance figés et leur dégradation sous inversion sont exposés dans summary.json. L'orientation vraie inversée, connue et corrigée par un oracle, restaure 9,5 %, mais cet oracle n'a pas le même accès à l'information.

Le **nul C7 nommé** d'égalité des lois marginales des observations non étiquetées est exactement satisfait pour les trois niveaux d'erreur de l'indice (10 %, 50 %, 90 %). Toute règle fondée uniquement sur ces marginales est incapable de distinguer leurs niveaux; aucun p-value n'est inféré. Le contraste cible-réponse conditionnel diminue de 0,81 à 0,09 sous inversion, même si la loi observable reste identique. C8 doit donc déclarer le transfert de calibration non identifié sans référence complémentaire. Une décision confiante n'est pas une certification.

Avec une troisième lecture, un indice indépendant mesuré sur un contexte *connu* peut aider à résoudre une orientation instrumentale inconnue commune à tous les essais; répéter l'indice sur le contexte inconnu ne lève pas sa symétrie. Sous le mélange équitable des orientations, l'erreur de la stratégie adaptative calibrée est 13,1 %, contre 27,5 % pour l'indice répété ou la stratégie fixe calibrée. Coût identique en nombre de lectures et perturbations cibles; coût matériel de la référence connu pourrait être différent. Le calibrant n'est pas infaillible.

Aucun des cinq contrôles structurels ne concerne l'universalité de la référence 4 ni la supériorité des 29 champs. Les résultats sont exacts dans le modèle stipulé. Ne pas les extrapoler à une machine. Le monolithe V3.2.5 et H8 restent inchangés.

Reproduction : Python 3, bibliothèque standard uniquement.
```sh
python s78_c.py
python audit_s78c.py
```
