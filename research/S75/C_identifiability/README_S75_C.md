# S75-C — C7 statistique, C8 métrologie : deux questions différentes

Le protocole et le script ont été figés et relus dans le dépôt privé avant la réserve (commit d11876aa060e6429879e53692770a5e34fd04f22). Aucun seuil ajusté. Les deux rejeux de 1 024 groupes indépendants (4 096 vues appariées) sont identiques octet pour octet.

## Résultats réservés (256 groupes par vérité)

| Vérité | Rejet du nul de mesure A | Rejet physique, canal complémentaire | Rejet physique, calibration erronée |
|---|---:|---:|---:|
| Stationnaire | 13 | 18 | 18 |
| Instrument seul | 256 | 9 | 256 |
| Physique seul | 256 | 256 | 256 |
| Compensation physique + instrument | 13 | 255 | 11 |

Le test de A = θ+g est **statistiquement légitime** sous son nul nommé : rejeter sur une perturbation instrumentale n'est pas un faux rejet de ce nul. Ce serait cependant une attribution physique fausse. De même, θ=2 et g=−2 annulent exactement A; le rejet physique ne peut être inféré du non-rejet de A. Deux systèmes θ=2,g=0 et θ=0,g=2 partagent exactement la même loi des observations lorsque les canaux sont redondants. La distinction ne dépend alors d'aucune sophistication statistique.

C8 refuse 100% des vues redondantes (rang 1) et presque redondantes (rang 2, effet minimal détectable nominal 27,32, contre une cible 2). L'observation complémentaire à budget égal permet une erreur-type 0,354 et un effet minimal détectable nominal 0,991. Avec la vraie calibration, la puissance est 256/256 et 255/256, mais la borne Wilson supérieure de 18/256 faux rejets stationnaires est 10,84%, au-dessus de 10%: **la porte conjointe préétablie des faux positifs échoue**. 4/5 critères, pas d'adoption. Les probabilités théoriques de faux rejet sont bien 5% dans ce modèle normal à variance connue; l'échantillon ne satisfait pas l'exigence empirique de confirmation.

Si le second canal est en réalité redondant mais déclaré indépendant, C8 accepte à tort et la fausse attribution du changement instrumental atteint 256/256. Une métrologie déclarée ne certifie pas sa calibration: celle-ci doit être contrôlée indépendamment.

Ce banc montre une distinction logique entre hypothèse nulle, identifiabilité, résolution et calibration. Aucun estimateur du monolithe n'est modifié, et les résultats ne démontrent pas de classe physique universelle. Les erreurs de mesure se réfèrent à des contrastes gaussiens indépendants connus; aucune donnée expérimentale réelle ni donnée individuelle humaine. 
