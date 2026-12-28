# S75-A — Séparer la question nulle de la capacité d'observer

## Conclusion

Le test ne valide pas une nouvelle classe physique ni un détecteur H8.
La séparation C7/C8 rend le **motif du refus** explicite, mais une
représentation typée et une porte fusionnée possédant les mêmes règles et
données ne peuvent pas diverger sur les décisions. La réserve confirme
leur égalité exacte sur 27 648 décisions. Le seuil de fausses alertes
préétabli n'est pas satisfait dans toutes les strates.

### Contrat et indépendance

512 groupes CAL sans rupture par appareil/contexte, soit 6 144 réalisations.
Le protocole, le code et les statistiques CAL ont été gelés et sauvegardés
avant ouverture de la réserve. Six appareils, trois contextes, deux
mécanismes de rupture, deux vérités et 192 groupes indépendants par cellule
(13 824 groupes, dont 6 912 nuls, 6 912 alternatives). Les deux modèles
sont appliqués aux mêmes groupes : ils ne constituent pas 27 648 unités
indépendantes. Trois fenêtres imbriquées (32/64/128 slots) entrent dans une
seule statistique maximum calibrée par groupe. Les p-valeurs empiriques sont
résolues au pas 1/513. Tous les critères, résultats et refus sont conservés.

C7 : adéquation du modèle nul nommé au **but d'attribution directe**, non
test d'identification automatique d'un contexte manquant. C8 : capacité de
l'instrument, selon des métadonnées de conception fixées (bruit déclaré,
résolution, temps, support et sensibilité à la taille cible .75).
C7-only utilise le test brut ou ajusté sans refus. H7-fused et H8-typed
disposent des mêmes valeurs, métadonnées, rangs et portes; seul le statut
de qualification sémantique diffère. Des scores incompatibles peuvent
être calculables sans devenir des preuves de changement physique.

## Résultats principaux

Modèle ajusté uniquement, sans pseudo-réplication :

| Politique | Couverture | Erreurs parmi décisions | Risque sélectif |
|---|---:|---:|---:|
| C7-only | 13 824/13 824 | 4 659/13 824 | .3370 |
| H7-fused | 2 304/13 824 | 116/2 304 | .05035 |
| H8-typed | 2 304/13 824 | 116/2 304 | .05035 |

Comparaison de risques **à couvertures différentes** : la réduction ne
démontre pas une information nouvelle ni une amélioration à couverture
égale. La couverture basse résulte du plan factoriel stressant, elle n'est
pas une estimation d'une couverture naturelle en exploitation.
Sur tous les nuls physiques, C7-only rejette 2 058/6 912. Avec H8,
60/1 152 nuls admissibles rejettent (5,208 %, Wilson 95 % [4,068;6,647] %),
et 5 760 nuls sont refusés. Refus ne signifie pas «pas de phénomène».
Sur les alternatives admissibles, puissance 1 096/1 152 = 95,14 %;
sur les alternatives propres 716/768 = 93,23 %. Si les refus sont inclus
dans le dénominateur de puissance opérationnelle, seuls 1 096/6 912
alternatives sont détectées (15,86 %), 5 760 sont refusées.

| Strate nulle admissible (ajustée) | Alertes/192 | Wilson supérieur |
|---|---:|---:|
| bonne, contexte absent, marche | 11 | 9,97 % |
| bonne, contexte absent, impulsions | 11 | 9,97 % |
| bonne, contexte calibré, marche | 7 | 7,33 % |
| bonne, contexte calibré, impulsions | 5 | 5,95 % |
| cadence paire, contexte absent, marche | 14 | 11,87 % |
| cadence paire, contexte calibré, marche | 12 | 10,61 % |

Le seuil préétabli conjoint point <=5 % et Wilson haut <=10 % est **échoué**.
La puissance propre >=70 %, le refus des attributions inadmissibles et
l'identité des deux implémentations réussissent. Les deux derniers sont
des garanties de contrat, non une preuve empirique d'une loi nouvelle.
Les intervalles Wilson individuels ne sont pas des bandes simultanées; le
maximum des trois fenêtres, lui, est calibré comme une famille par groupe.

### Contre-exemples

Sur l'instrument propre, marche et contexte instrumental calibré, aucun
changement physique : le modèle brut rejette 192/192, et le modèle ajusté
7/192. Le premier peut rejeter correctement une hypothèse de **constance
de niveau observé**; il ne répond pas au nul de changement physique
direct. H8 refuse cette attribution avec le motif C7.

Cadence paire et mécanisme impulsionnel impair : observations exactement
égales entre 64 couples témoins nul/alternative (mêmes bruits). Sur les
192 nuls et 192 alternatives réellement indépendants (contexte absent),
la référence seule signale respectivement 8 et 6; H8 refuse tous les
cas pour sensibilité nulle. L'information est absente dans cette
projection, indépendamment de la sophistication du calcul. Ce témoin ne
démontre pas qu'une cadence paire serait insatisfaisante pour tous les
mécanismes : la marche durable reste observable.

Les 27 648 décisions jumelées se répartissent en 10 368 C8 inadéquats
seuls, 3 456 C7 inadéquats seuls, 10 368 tous deux inadéquats, et 3 456
qualifiés (1 738 rejets / 1 718 non-rejets). Ce découpage aide à demander
une nouvelle mesure lorsqu'il s'agit de C8, ou un modèle/une calibration
du contexte lorsqu'il s'agit de C7. Les diagnostics ici découlent des
contrats déclarés; les inférer depuis les séries seules est un problème
distinct.

## Reproduction et limites

- `python s75_a.py calibrate` recrée les références à partir des graines.
- `python s75_a.py held --suffix _new` vérifie le gel et recrée la réserve;
  les fichiers `decisions.csv` et `summary.json` sont identiques à l'octet
  dans deux exécutions.
- `python audit.py` a vérifié 470 101 assertions, les 13 824 graines,
  les empreintes des entrées, les 27 648 rangs et décisions, le contrôle
  de fausses alertes et les 64 alias. L'audit indépendant a initialement
  perdu le signe de zéro IEEE lors de l'arrondi scalaire Python; correction
  limitée au comparateur (np.rint), pas aux résultats gelés.
- Les entrées sont intégralement reconstructibles par `seed`, le script
  et l'environnement indiqué; aucune donnée humaine. Les empreintes des
  observations sont dans le CSV.
- Le banc utilise un détecteur simple, pas les 29 estimateurs TLog. Le
  but est de distinguer les concepts et de contrôler les autres bancs
  de S75. Aucun pipeline ni texte théorique original n'a été modifié.
- Le t=0, la forme et l'amplitude minimale sont des paramètres de design
  connus. Ici, les conditions de contexte et le bruit sont fournis au
  test, et ne sont pas estimés en aveugle. Aucun résultat ne certifie une
  causalité, une criticité physique générale ni la référence universelle 4.
- Même les conditions qualifiées ne garantissent pas le seuil empirique
  strict par strate. Ne pas déduire la validité de l'instrument ni du
  modèle à partir de la seule absence de rejet.

Recommandation : garder C7/C8 comme états distincts de qualification
expérimentale; ne pas intégrer un nouveau verdict physique automatique
sur ce banc, et ne pas ajuster les seuils au vu de cette réserve.
