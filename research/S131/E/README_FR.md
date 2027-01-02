# S131-E — C1 à C10 : rôle, information et limites de la qualification
**V3.6.5 intacte.** Audit de logiciel et de logique conditionnelle, exclusivement synthétique. Aucune adoption de nouvelles classes physiques, aucune modification de référence 4.

## Ce que fait effectivement le monolithe
| Rôle | Route et statut |
|---|---|
| C1 confinement, rétention, fuite | H8 : mesures directes déclarées, proxys descriptifs si demandés ; pas de preuve physique automatique. |
| C2 saturation/rugosité | H8 : 7 des 29 champs historiques. |
| C3 criticité/géométrie | H8 : 5 champs historiques. |
| C4 criticité/ralentissement/réponse | H8 : métriques directes déclarées et proxys ; pont réponse-fluctuation optionnel sous modèle externe précis, pas une mesure automatique. |
| C5 complexité | H8 : 6 champs historiques. |
| C6 chaos/divergence | H8 : 11 champs historiques, plusieurs dépendances, aucun chaos certifié par eux. |
| C7 nuls | H8 mono et nulls par membre multiflux, Holm local/joint ; aucune calibration du profil de paires, ni hypothèse universelle. |
| C8 observabilité, métrologie, identifiabilité | H8 préqualification et support, référentiel déclaré, diagnostics de m, inverse fini et enveloppes externes, aucune indépendance physique vérifiée. |
| C9 métrologie/calibration candidate | Contrat optionnel d'incertitude inverse et qualification référentiel/réponse ; boîtes exactes déclarées, rang de calibration déclaré et provenance, pas de calibration automatique. |
| C10 acquisition/transfert candidate | Menu d'acquisition inverse : compter les paires de boîtes disjointes à partir de la vue déclarée ; pas de coût optimisé, pas d'acquisition exécutée, pas de transfert vérifié. |

Le registre principal contient **C1–C8** et les 29 valeurs séparées (7+5+6+11). C9/C10 sont des rôles candidats dans les contrats externes, pas deux nouveaux estimateurs ou deux classes physiques de plus. Les rôles sont non exclusifs et non ordonnés. Les routes réelles sont --h8/--analyze (mono/multiflux), --inverse-catalog ou H8 observability.inverse_catalog (C8, option MC, class_mc, incertitude C9 et menu C10), et les autres composantes optionnelles observability (envelope, reference, atlas, reference_frame, response_fluctuation). Aucune conversion automatique vers le catalogue des 29 valeurs H8. La déclaration de classes MC ne remplace pas C7 ; elle accepte seulement C1–C6 déclarés par hypothèse, ou appartenance inconnue. La fréquence uniforme de lignes n'est ni prior physique ni posterior.

## Banc exact : distinguer les fonctions
Les 16 états latents (x,y) sont dans {-4,0,4,8}². On observe s=x+y sur target micro, r=2s sur control méso (redondance), d=x−y sur flux macro et a=x sur axis macro. Les quatre mesures ont même unité synthétique et boîtes modèle ±1. Le référentiel temporel H8 et ces mesures externes sont distincts ; les étiquettes des rôles ne les rendent pas indépendants. Les 9 scénarios sur chaque état donnent 144 requêtes, 576 vues avec oracle rationnel indépendant. L'état vrai est connu uniquement dans le protocole synthétique ; le moteur ne reçoit pas cette vérité comme verdict.

| Scénario | Candidats totaux après les quatre rôles (16 cas) | Vérité non exclue, sur 16 | Singleton vrai/fausse unique, voie incertitude |
|---|---:|---:|---:|
| Nominal, mesure ±.5 | 16 | 16 | 16/0 |
| Mesure large ±9 | 82 | 16 | 0/0 |
| Plan, mesures complémentaires manquantes | 44 | 16 | 0/0 |
| Résolution flux non déclarée | 44 | 16 | 0/0 |
| Flux/axis futurs | 44 | 16 | 0/0 |
| Métadonnées flux manquantes | 44 | 16 | 0/0 |
| Transfert caché | 14 | 0 | 0/14 |
| Transfert discordant déclaré | 44 | 16 | 0/0 |
| Catalogue incomplet, état vrai absent | 0 | 0 | 0/0 |

Les 2 autres cas de transfert caché sont hors catalogue. Les singletons sont conditionnels, jamais certifiés physiques.
**C8** : target seul donne 44 candidats au total sur les 16 cas et seulement 2 singletons ; ajouter le control redondant ne modifie rien à résolution adéquate. Cette ambiguïté est structurelle ; améliorer la précision du même type d'information ne la supprime pas. Le flux complémentaire donne 16/16 singletons vrais et contenance conditionnelle robuste sous les boîtes déclarées. 
**C9** : les quatre rôles existent mais si l'erreur instrumentale est élargie, 82 candidats restent et aucune contenance robuste ; si la résolution ou la provenance n'est pas qualifiée, la vérité reste non exclue, sous support irrésolu. Ni une boîte ni une appartenance n'est calibrée physiquement par le code. 
**C10** : dans PLAN, la vue redondante compte 46 paires au total sur 16 requêtes (les mêmes paires peuvent réapparaître selon l'état vrai). Flux et axis séparent chacun 46/46 de ces paires sous les prédictions déclarées ; aucun accès ni coût réel établi. L'information complémentaire est utile sous le modèle, mais le transfert non détecté peut sélectionner un état entièrement faux. La classe candidate C10 ne peut être inférée d'une meilleure métrique seule.

## Limite concrète de l'interface : les voies ne conditionnent pas sur le même ensemble
La même série H8, le même préfixe, les mêmes nuls C7 sont conservés à l'octet (SHA canoniques) quand on change les prétentions externes d'un catalogue. Cas synthétique H05 :
- nominal : legacy et incertitude H05 ;
- transfert caché : les deux choisissent conditionnellement H02 (faux) ;
- transfert déclaré incohérent : C9 conserve H02, H05, H08 sous qualification non résolue. **La voie inverse historique et class_mc restent pourtant H02**, avec status CONDITIONAL_SINGLE_COMBINATION_NOT_CERTIFIED ; le menu C10 legacy dit ALREADY_QUALIFIED_OBSERVATION sur les deux mesures discordantes. 
Sur les 16 transferts déclarés, C9 préserve 16/16 vérités et 16/16 vues non résolues, mais legacy garde 14 faux singletons et 2 hors-catalogue. Le MC est exact par rapport à son propre ensemble legacy, pas par rapport à l'ensemble qualifié par C9. Ce n'est pas un défaut de calcul de l'intersection : c'est une frontière de contrat et un risque d'interprétation. 
Le résultat expose déjà les deux ensembles (legacy_not_excluded_ids dans uncertainty, possible_ids), et flags legacy_inverse_unchanged, legacy_class_mc_unchanged, MC_certifies_uncertainty=false, aucune preuve physique ; le label local du menu C10 et la portée locale du MC ne disent toutefois pas assez clairement qu'ils ignorent les refus supplémentaires C9. Un consommateur automatisant une acquisition pourrait choisir un singleton ou conclure que la mesure est déjà qualifiée à tort. 
**Recommandation minimale (aucun code modifié)** : lorsqu'une requête active l'incertitude, ajouter au résultat de la vue une comparaison de portée (concordance/désaccord, ensembles distingués, disponibilité de la qualification), puis aux deux sorties historiques class_mc et acquisition un champ explicite conditioning_set=legacy_not_excluded_ids et uncertainty_contract_applied=false, avec une qualification de décision DECLARED_SCOPE_CONFLICT si désaccord ou qualification irrésolue. Ne pas écraser les statuts historiques ni créer un nouveau moteur. Une option future de projection sur l'ensemble qualifié C9 pourrait réutiliser les mêmes fonctions d'étiquettes, MC et paires après le calcul de qualification ; préciser que possible_ids inclut l'inconnu et que robust_contained_ids n'est pas une preuve de mécanisme. Ne pas réutiliser la fréquence legacy comme probabilité de vérité ; tester le cas du transfert déclaré, catalogue incomplet, enveloppes statistiques et futurs paquets avant adoption.

## C7, mécanismes et disponibilité
4 groupes synthétiques, 2 fenêtres par requête, 4 cas H8 : 
- IID et trois références externes IID, échangeabilité déclarée : 196 rangs sur huit familles fenêtres ; support interne limité, minimum théorique p=0.5 avec B=3. 
- Mêmes observations et mêmes références mais échangeabilité explicitement non déclarée : 8/8 familles descriptives, zéro rang. 
- Axe des références décalé : 8/8 refus nommés, zéro rang.
- AR(1) rho=.85, permutation brute avec hypothèse IID invalide dans le générateur : 187 rangs conditionnels, pas une preuve de validité du nul. L'outil ne vérifie pas l'échangeabilité réelle, ce qui est explicitement déclaré.
Les 28 champs numériques par famille (56 tests par cas avec deux fenêtres) et corrections Holm reproduites. Aucun p-value certifie une classe physique. B=3 ne permet pas un test de puissance ou taux d'erreur global.
Le multiflux exécute les nuls par rôle, le témoin supplémentaire utilise deux rôles cibles redondants : 112 tests numériques et 112 corrections Holm jointes contrôlées, mais pair_profile_nulls NOT_CALIBRATED (le nul de chaque rôle n'est pas le nul du contraste de deux rôles). 
Les mesures externes C1/C4 direct_measures acceptent valeur et provenance déclarées mais pas de champ disponibilité par mesure : modifier 1 à 999 change le rapport même à cutoff fixé, fournir available_at_exclusive est rejeté par le schéma. Une qualification prospective de cette donnée est donc à la charge de l'appelant ; il ne s'agit pas d'une fuite automatique du suffixe brut. Recommandation distincte : un opt-in strict d'horloge/disponibilité des mesures externes C1/C4, ou refus de celles-ci si déclaration insuffisante, sans casser les routes historiques.

## Intégration logicielle
H8 multiflux 4 rôles×2 fenêtres×29 = 232 champs, 116 profils signés, 348 orientations, avertissement copie cible. Le futur non décodable dans les flux est ignoré, future payload inverse et réponse-fluctuation non exposés (refus avant décodage). Cutoff incohérent, rôle dupliqué et unité discordante refusés. Ajouter catalogue et réponse-fluctuation ne modifie pas le rapport H8 historique. Trois CLI réelles mono/multi/inverse = API en JSON canonique ; R0 a arrêté sur comparaison Python tuple/liste inadéquate, correction de test R1 sans changer science ni moteur. 
Pont réponse-fluctuation nouveau témoin exact à deux modes A=(3,5), λ=2,h=1,q=4 : R0=4/15, R1=17/225 compris dans sécantes extérieures [7/120,13/120]. Trois identifiants d'acquisition distincts ne prouvent pas l'indépendance ; une collision explicite est refusée et le paquet futur est refusé. C7 du pont spécifie aucun test de nul, C9 aucune calibration automatique et C10 acquisition indépendante déclarée seulement. 
Audit indépendant 23 473 assertions (ensemble rationnel, MC/étiquettes/dénominateurs, pair counts, C7 ranks/Holm et intégration) ; témoin joint supplémentaire 112 corrections Holm. Tout moteur, protocole et résultats intacts; aucune référence 4 universelle. Les tests sont des contrats, non une validation empirique générale de C1–C10.

## Reproduction
Utiliser V3.6.5 SHA a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4.
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --core TLog_V3_6_5_Universel_Candidate.py --out replay
python audit.py --result replay/results.json --out audit_replay.json
OPENBLAS_NUM_THREADS=1 python witness.py --core TLog_V3_6_5_Universel_Candidate.py --out witness_replay.json
```
Données entièrement synthétiques. Aucun code du cœur modifié. Le calcul d'incertitude instrumentale réelle, le transfert vers nouveau domaine, les garanties de liens entre acquisition physique et H8, les nuls des profils inter-rôles, la validité externe et les classes physiques C1–C10 restent non démontrés.
