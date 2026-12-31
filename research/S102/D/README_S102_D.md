# S102-D — Démonstration consolidée et contrôles
Voir NOTE_CONDITIONNELLE_FR.md. Le résultat S101 J>4ε est maintenant prouvé nécessaire et suffisant pour une distinction garantie au pire cas, **uniquement** entre deux familles avec paramètres terminaux libres, vraies bornes simultanées uniformes et axe log déclaré. À J≤4ε, construire explicitement deux mondes compatibles avec la même mesure; l'abstention est alors légitime. Sans hypothèse sur les erreurs réelles ou sur les familles physiques, aucune preuve universelle.
 
| Contrôle analytique sur la grille préfixée | Résultat |
|---|---:|
| Cellules (les deux familles vraies) | 26 250 |
| Alias constructifs | 16 896 |
| Exclusion garantie de la famille concurrente | 9 354 |
| Exclusions perdues en utilisant le maximum des trois rayons | 2 622 |
| Paires asymétriques (vraie P vs vraie H) | 306 |
| Contrôles exacts de seuil uniforme | 1 050 |
| Frontières ε=J/4 et ±10 % | 540 |
| Invariances d'orientation/translation | 420 |

Ces nombres ne sont pas des fréquences empiriques dans la nature. Les groupes sont des constructions analytiques, non des observations de systèmes physiques. Deux oracles indépendants sur la même grille : R0 par bissection, R1 par interpolation affine en coordonnées appropriées; ils produisent exactement le même JSON, et le rejeu R1 est identique. Aucun cas de réserve S101 réutilisé. Aucun dossier individuel ou privé inclus. 
   
Rejouer: depuis D, `python minimax.py --output RESULTS_REPLAY.json` (bissection, plus lent) puis `python minimax_r1.py --output R1_REPLAY.json`. Les protocoles et scripts ont été gelés avant les exécutions correspondantes. Les preuves sont mathématiques; les calculs aident à trouver des erreurs de mise en œuvre, ils ne remplacent pas les démonstrations.
