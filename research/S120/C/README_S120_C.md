# S120-C — Observabilité (C8), qualification (C9) et acquisition (C10), candidates méta

**Conclusion:** la qualification d'une mesure, la possibilité d'identifier une question et la décision d'acquérir plus d'information sont trois problèmes distincts. Aucun choix universel d'acquisition n'est justifié. Le moteur V3.6.0 et ses 29 estimateurs/C1–C8 historiques demeurent intacts.

## Objet et périmètre

Catalogue fini non linéaire de 36 hypothèses, quatre vues initiales (axe/cible/contrôle/flux) et quatre projections (dynamique, instrument, contexte, transport). Les canaux synchrones et de même unité ont une rotation déclarée entre cible, contrôle, flux. L'axe temporel ne devient pas une cible. Une même dynamique peut donner un résultat différent d'une autre dynamique à cause d'un instrument, et un échange des réponses A/B produit des alias des quatre observables initiales. Aucune moyenne inter-estimateurs n'est introduite. Les interventions sont des interventions fictives du modèle, pas des observations permettant une attribution causale réelle.

Le catalogue et le protocole précèdent les observations; 64 groupes DEV et 320 HELD, 40 par condition. 1 536 + 7 680 décisions appariées (choix, budgets, intervention autorisée ou non) sur 384 groupes distincts. Les bruits, rotations et alternatives sont tirés indépendamment des graines S119. Les huit scénarios sont des constructions synthétiques, pas des prévalences réelles. La référence 4 n'est pas testée par ce banc.

## Métrologie et exactitude des ensembles

L = hypothèses compatibles dont toutes les coordonnées effectivement déclarées de la vue sont qualifiées; U = ensemble des hypothèses non exclues. Le certificat par question est conditionnel: L non vide et projection(U) singleton, sous l'hypothèse que les enveloppes et le catalogue décrivent réellement le monde. Une observation refusée reste dans la vue avec un motif distinct et empêche la complétude de L; elle n'exclut pas à tort une hypothèse de U. Les quatre motifs préfixés (sous résolution, hors support d'apprentissage déclaré, désalignement, capteur défectueux déclaré) ne sont pas appris à partir des labels. Ces tests étudient la procédure sur des motifs déjà déclarés, **pas la capacité automatique de détecter ces problèmes**. À budget 960, fixe et interventions disponibles: 40/40 rétentions du vrai état pour chacun, 40/40 abstentions par question de dynamique; aucune certification forcée. Cette abstention globale conservatrice ne prouve pas que toute sous-vue qualifiée est non identifiable.

Une non-identifiabilité physique ou instrumentale n'est pas réparable en ajoutant des répétitions: accès limité à la répétition, seulement 11/40 labels de dynamique conditionnellement uniques, indépendamment du budget au-delà de 480. En revanche, quand l'enveloppe est invalidée par un biais caché cohérent qui échange les rôles latents du système et de l'instrument, même un ensemble non vide peut être trompeur. La rétention du vrai état tombe jusqu'à 15/40. Le cas « dynamique réelle » change la valeur latente A entre un état antérieur déclaré et l'état présent, B inchangé; il s'agit de l'identification du label courant, pas d'un détecteur temporel de rupture ni d'un calcul de causalité sur l'état antérieur.

## Coûts et arbitrage

Les coûts sont des compteurs déclarés des tâches dominantes, dont chaque tentative prospective, projection et intersection; les comparaisons non utilisées restent payées. Le cap est identique par groupe et stratégie; la dépense réelle du compteur diffère. Les unités ne sont ni euros, ni joules, ni temps CPU. L'émission finale de rapport, le tri, accès mémoire/Python et la simulation expérimentale des vérités ne sont pas comptés dans la décision; la vérification complète n'est pas un modèle de coût physique. Le choix « minimax » est une heuristique locale (pire nombre de labels dynamique restants, puis coût), non une politique globale optimale. Le choix contextuel utilise une règle déclarée sans entraînement. Les charges initiales varient selon l'ordre de traitement; à budget insuffisant, l'ordre peut laisser une coordonnée non testée. Cette insuffisance est conservée par BUDGET_REFUSED. Sans contrainte initiale limitante, l'oracle a constaté l'invariance logique des six permutations sur 48 groupes indépendants du banc.

À budget 480, interventions du modèle accessibles, condition nominale:

| Politique | Bonne dynamique /40 | Faux | Coût moyen |
|---|---:|---:|---:|
| Fixe |36|0|403,9|
| Aléatoire |38|0|380,8|
| Contextuelle |31|0|368,8|
| Minimax |12|0|433,7|

À 960, minimax atteint 40/40 mais coûte 756,8 en moyenne. Avec la prédiction manquante de complément, L peut diminuer lorsque des acquisitions supplémentaires sont déclarées. Plus de budget ne garantit donc pas davantage de certifications sur la vue complète: fixe 36→29/40 et aléatoire 38→35/40 entre 480 et 960, sans exclusion du vrai état. Un certificat antérieur d'une sous-vue devrait rester explicitement rattaché à cette sous-vue et à ses hypothèses, pas être transformé en conclusion physique.

En biais caché (enveloppe invalide), budget 480:
- fixe 13 réponses correctes/22 fausses; aléatoire 14/22; contextuelle 15/20;
- minimax 15/0, grâce à l'abstention, sans validation de robustesse. À 960, minimax 15 correctes/25 fausses, et vrai état retenu dans 15/40. Il n'existe pas de protection universelle par budget.

Les résultats détaillés (par question, scénario, accès intervention et budget) sont dans summary_HELD.json. Le graphe acquisition.svg visualise les contrastes conditionnels, sans transformer l'abstention en erreur prédite.

## Contrôle logiciel réel

Monolithe V3.6.0 R2 SHA 4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a. Deux rejeux CLI exacts; sortie --inverse-catalog L et U identiques à l'oracle initial. Observation future préserve U, ne donne aucun candidat complètement vérifié dans la vue future. Dans --h8, une rotation déclarée (cible/contrôle/flux) conserve exactement les 348 valeurs/métadonnées brutes (29 × 4 rôles × 3 échelles), 348 profils signés, 1044 orientations. L'axe reste inchangé; les relations orientées ne sont pas supposées invariantes. La cible future non décodable fait refuser le rapport joint; le catalogue externe reste indépendant et ne répare ni ne certifie le signal H8. Ce témoin logiciel n'alimente pas l'expérience inverse scalaire.

Audit indépendant de l'oracle d'intervalles, projections, droits d'acquisition, budgets, coût de mesure et conservation, **436 842 assertions** (dont 32 256 vérifications par question de non-fausse certification dans les enveloppes nominales; non pas 436 842 données physiques indépendantes). DEV/HELD synthétiques et rejeux identiques à l'octet près par paire; aucune nouvelle validation physique, aucune promotion de C9/C10, pas de changement du noyau.

## Commandes de reproduction

    python campaign.py --cohort DEV --output private/DEV
    python campaign.py --cohort HELD --output private/HELD
    python campaign.py --cohort DEV --output private/replay_DEV
    python campaign.py --cohort HELD --output private/replay_HELD
    python audit.py --private private --output audit_replay.json
    python plot.py --summary private/HELD/summary.json --output acquisition_replay.svg
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python cli_check.py --core /chemin/TLog_V3_6_0_Universel_Candidate.py --output integration_replay

Les données proviennent exclusivement du générateur synthétique public. Les traces détaillées sont archivées en privé pour commodité, sans donnée individuelle humaine ni source tierce. Les coûts et contrôles sont entièrement rejouables à partir de la source. Aucun résultat négatif exclu.
