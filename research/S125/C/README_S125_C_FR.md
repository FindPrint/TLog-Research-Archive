# S125-C — Le ralentissement est un mécanisme, non un synonyme de dimension

**Aucun gain universel des 29 champs ni aucun fondement universel de la référence 4 n'est confirmé.** Un résultat conditionnel beaucoup plus précis est obtenu : les observables de récupération et les indicateurs passifs se dissocient selon le mécanisme et l'acquisition. La V3.6.2 est inchangée.

## 1. Expérience et garde-fous

72 groupes indépendants, 288 mondes simulés, 1 440 batteries F3 réelles et 41 760 champs. Deux familles OU scalaire et oscillateur amorti 2D sont présentes en développement (32 groupes, 24 TRAIN + 8 CAL) et en réserve (24 groupes). Une troisième famille, mélange observable de deux modes de relaxation, est entièrement nouvelle (16 groupes TRANSFER). Quatre mondes appariés :

- ralentissement par diminution du taux lambda, bruit d'innovation inchangé ;
- même ralentissement, bruit ajusté pour variance stationnaire théoriquement constante ;
- augmentation de variance par bruit seul, appariée à la première situation mais lambda fixé ;
- témoin sans ralentissement : saut de moyenne (OU/mélange) ou changement de fréquence (oscillateur).

Les trois epochs sont des simulations stationnaires à paramètres distincts, pas une trajectoire continue vers un point critique. Le témoin avec saut de moyenne rompt exprès cette stationnarité d'observation. L'oscillateur amorti est un modèle linéarisé d'approche de Hopf ; aucune bifurcation n'est observée. L'axe observé scalaire, la cadence (1 ou 2) et les fenêtres (48/80/128 observations) sont explicités. La cadence est équilibrée mais varie entre groupes ; son effet causal n'est pas isolé par un plan apparié. Les fenêtres terminales finissent toutes avant leur événement d'intervention déclaré. La mesure de la réponse après intervention, les paramètres de génération, les étiquettes de test et l'état complet ne font pas partie des prédicteurs passifs ; l'état complet est réservé au diagnostic VAR séparé. Les 29 entrées sont conservées individuellement, par famille et par profils de différences signées, sans moyenne inter-ancres.

## 2. Ce qui ralentit réellement

On impose dans le modèle une réduction du taux de retour de lambda à lambda/4. Le contraste simulé entre une intervention datée et un contrôle apparié, partageant le même bruit futur, fournit une lecture indépendante fonctionnellement de la récupération : norme du contraste à t=0, puis **premier tick après le dernier dépassement strict de 1/e** de cette norme sur 128 ticks. Ce n'est ni la première traversée ni le seuil mesuré à partir d'un pic recherché. La pente du log de la norme aux ticks 32 et 64 donne une seconde lecture du taux lent. Dans les 864 réponses, les identités analytiques et le contraste numérique concordent (écart maximum < 10^-12).

| Modèle réservé | Retour durable moyen final, CSD | Retour témoin sans CSD |
|---|---:|---:|
| OU (état 1D) | 15,42 ticks | 4,17 ticks |
| Oscillateur (état 2D) | 17,25 ticks | 4,75 ticks |
| Mélange (état 2D, observé 1D) | 10,88 ticks | 3,38 ticks |

La différence du mélange est importante : le retour rapide initial comporte deux modes, alors que la pente tardive cible le mode lent. Ne pas assimiler temps de première traversée, récupération durable et inverse du taux spectral lent.

**Pourquoi les indicateurs passifs ne coïncident pas.** Pour l'OU discret X(t+1)=rX(t)+ε, r=exp(-lambda), la variance stationnaire vaut σ²/(1-r²). À lambda fixe, changer σ change la variance mais pas la dynamique de retour ; à variance fixe, changer lambda change le retour sans imposer une hausse de variance. Pour l'oscillateur A=rR(ω), lag1 scalaire=r cos(ω) sous covariance isotrope, tandis que le retour en norme décroît comme r^t. Fréquence et amortissement ne se déduisent pas l'un de l'autre. Pour le mélange indépendant, l'ACF est une combinaison de deux exponentielles dont les poids dépendent de l'acquisition. Le contraste d'état a une norme sqrt((exp(-2 lambda t)+exp(-1,1 t))/2), d'où la différence de récupération initiale et tardive.

Exemples réservés :
- Sur OU, le bruit seul augmente la variance dans 12/12 groupes, alors que CSD à variance théorique constante ne l'augmente que dans 5/12. Les deux CSD ont pourtant le même retour, et lag1 augmente dans 12/12 groupes.
- Dans l'oscillateur à fréquence modifiée sans CSD, l'erreur absolue moyenne sur lambda est 0,7925 pour AR1, 0,0961 pour AR2 et 0,0307 pour VAR sur état complet. VAR nécessite toutefois une acquisition supplémentaire et ne constitue pas un comparateur à coût égal.
- Dans le mélange réservé au transfert, le saut de moyenne sans CSD donne une hausse médiane de lag1 de 0,3028 contre 0,0910 pour CSD à variance constante. Un indicateur peut signaler un changement fort sans identifier son mécanisme.

## 3. Test des 29 estimateurs et de leurs interactions

Brier binaire réservé (plus bas = meilleur), mêmes données passives et deux apprenants agnostiques :

| Caractéristiques | HELD LR | HELD ET | TRANSFER LR | TRANSFER ET |
|---|---:|---:|---:|---:|
| BASE classique | 0,052102 | 0,019258 | 0,152705 | 0,191332 |
| BASE + 29 | 0,040768 | 0,022155 | 0,185345 | 0,219895 |
| BASE + 29 + profils signés | 0,042532 | 0,027226 | 0,201293 | 0,228293 |
| BASE + C3/C5 (choix CAL) | 0,041354 | 0,017053 | 0,165955 | 0,189658 |

**0/8 portes primaires franchies.** Il existe des gains locaux : C3/C5, sélectionnée en CAL indépendamment de HELD pour les deux apprenants, améliore les deux scores en HELD. En transfert, le petit gain ET ne se reproduit pas sur LR. Cette sélection parmi 15 combinaisons et 29 individus est exploratoire et non un test d'adoption. Les scores BASE en HELD sont déjà élevés (ET 100% des mondes correctement classés) sur ce plan synthétique favorable ; cela ne démontre pas que les comparateurs classiques sont universellement suffisants.

Le fichier diagnostics.json conserve les directions séparées des 29 champs par famille, mécanisme et réserve (analyse descriptive secondaire). TwoNN/LB, D2 et InformationD1 ne sont pas des mesures automatiquement comparables à la dimension spatiale déclarée : ce sont ici des estimateurs temporels du signal, liés à un support reconstruit et à des choix d'échelle. À référence descriptive 4, les franchissements entre première et dernière epoch pour D2/InformationD1 sur les 40 paires réservées de chaque type sont :

| Monde | D2 | InformationD1 |
|---|---:|---:|
| CSD bruit fixe | 14/40 | 24/40 |
| CSD variance fixe | 14/40 | 26/40 |
| Bruit seul | 15/40 | 26/40 |
| Saut de moyenne/fréquence | 23/40 | 28/40 |

La dimension latente d=1 ou 2 ne change jamais ; le taux de retour, lui, change. Aucun de ces franchissements ne certifie un seuil physique universel ni une référence 4. Les estimateurs géométriques C3/C5 peuvent toutefois signaler une transformation de la structure observée et servir de complément : leur gain de généralisation reste à vérifier sur d'autres mécanismes.

## 4. Conclusion pour TLog

Le CSD est une propriété de récupération d'un système dans un contexte, pas une famille unique d'estimateurs. C4 peut accueillir la mesure spécifique de récupération et ses témoins, tandis que C3/C5/C6 renseignent d'autres manifestations. C7 doit tester bruit, déplacement de fréquence et changements de support ; C8/C9 distinguer ce qui est observé et l'incertitude ; C10 décider si un test de réponse indépendant ou une observation additionnelle est requis. Aucun nouveau verdict automatique et aucune modification du noyau ou de la référence 4.

Le témoin du retour est construit avec intervention/contrôle appariés au même bruit futur, mécanisme simulé favorable ; ce n'est ni une mesure indépendante sur données réelles ni un test prospectif de bifurcation. Il faut désormais une mesure physique réelle du retour et des nuisances, avec horloge et provenance, puis un transfert indépendant. Les bootstrap percentiles groupés sont des intervalles nominaux corrigés pour huit contrastes, pas une garantie universelle de couverture.

## 5. Reproductibilité

Protocole gelé avant calcul. Une erreur Python de construction du vecteur direction (division d'une liste) a interrompu la première exécution R0, avant tout résultat consolidé. Correction purement syntaxique R1, aucun changement de protocole, semences, modèles, critères ni données sélectionnées. Le journal R0 est conservé dans l'archive privée.

    python run.py --core /chemin/TLog_V3_6_2_Universel_Candidate.py --output mesures_rejeu.json --workers 2
    cmp measures.json mesures_rejeu.json
    python analyze.py --measures mesures_rejeu.json --output resultats_rejeu.json --workers 2
    cmp results.json resultats_rejeu.json
    python audit.py --core /chemin/TLog_V3_6_2_Universel_Candidate.py --measures mesures_rejeu.json --results resultats_rejeu.json --output audit_rejeu.json
    cmp audit.json audit_rejeu.json
    python describe.py --measures measures.json --output diagnostics.json
    python plot.py --results results.json --diagnostics diagnostics.json --directory .

Audit indépendant : 54 689 assertions (2 900 champs recalculés), constante, valeur manquante et série trop courte refusées avant calcul. Aucun élément empirique/individuel ni tiers dans cette campagne.
