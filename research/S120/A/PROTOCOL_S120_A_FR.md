# S120-A — Contrat opt-in certificat logique par question, V3.6.1 candidate

Parent gelé V3.6.0 SHA256 4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a. Aucun changement des 29 champs, des théories ni des classes historiques. Une seule intégration dans le catalogue inverse existant : même route --inverse-catalog, même H8 observability.inverse_catalog, même schéma de base tlog-finite-inverse-v1. Sans option, anciennes entrées/sorties logiques et décisions inchangées. Aucune simulation intégrée, pas de verdict physique ou causal.

## Entrée supplémentaire explicitement opt-in

Clé top-level "certificate_contract" :
- schema="tlog-finite-inverse-certificate-v1"
- scope="DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY"; provenance texte littéral, scope_description texte de la portée
- cinq booléens stricts: finite_catalog_scope_complete_declared, observation_bounds_valid_declared, exact_rectangular_predictions_declared, outer_envelopes_valid_declared, joint_cartesian_feasibility_declared. Le dernier signifie explicitement que la faisabilité conjointe de toute vue est exactement l’intersection des produits cartésiens des coordonnées (prédictions **et** observations), sans paramètre nuisance commun ni corrélation contraignante non représentée. Si false, les disjonctions marginales restent réfutantes sous les autres garanties mais aucun témoin conjoint L n’est attribué, même si toutes les marges exactes se chevauchent.
- Le gel antérieur à l'observation déjà déclaré dans catalog doit aussi être true pour publier le certificat conditionnel. Aucune de ces garanties n'est vérifiée physiquement par le moteur. Une portée déclarée ne prouve pas que le vrai mécanisme y appartient.
 
Sous cette option, chaque paquet de prédiction présent exige fidelity:
- robust_exact : un declared_bound ponctuel ou intervalle/catégories exactes **dans le rectangle déclaré**, pas un estimateur incertain présenté comme exact. Possibilité de joindre outer_envelope={provenance,bounds/categories} ; bornes fermées, inclusion exacte obligatoire du rectangle robuste dans l'enveloppe. Toute contradiction structurelle => refus strict.
- fast_outer_envelope : declared_bound externe contenant, sous déclaration, toute prévision exacte possible de cette coordonnée ; pas un témoin d'existence. Enveloppe et observation disjointes peuvent exclure seulement si les enveloppes et observations sont déclarées valides.
- unexamined : status=not_established, pas de bornes; absence de paquet équivalente à non examiné.
Les anciens paquets legacy ne changent pas; les clés fidelity/outer_envelope refusées hors option pour éviter toute interprétation silencieuse. Un champ historique reste typé selon backend, aucune conversion automatique d'estimand.

## Construction et décisions

U = états non exclus par disjonction qualifiée exacte ou enveloppe externe déclarée valide. L = états compatibles dont **toutes** coordonnées incluses possèdent observations qualifiées et robust_exact avec intersection non vide sous hypothèses rectangulaires déclarées. Une projection q(U) singleton n'est pas un témoin d'existence. Si observation invalide ou prévision robuste/enveloppe non déclarée valide, son test ne peut ni exclure ni établir de témoin; le motif nommé reste visible. Si le catalogue n'est pas déclaré complet dans sa portée ou si le gel ne l'est pas, sous-ensembles éventuellement descriptifs restent conditionnels et tous certificats sont bloqués. Une observation future ou résolution non déclarée est non qualifiée; elle empêche le témoin, ne déclenche pas l'exclusion. Un autre test disjoint qualifié peut néanmoins réfuter l'hypothèse intacte.
Le statut support de V3.6.0 reste tel quel (s'abstient si U\L non vide), ajouté status logique par question séparé :
  U vide : CONDITIONAL_CATALOG_REFUTED;
  |q(L)|≥2 : CONDITIONAL_PROVEN_LABEL_AMBIGUITY;
  L non vide et q(U) singleton : CONDITIONAL_UNIQUE_LABEL;
  L vide et U non vide : NO_EXACT_COMPATIBILITY_WITNESS;
  sinon : CONDITIONAL_LABEL_UNDETERMINED.
  déclarations insuffisantes : ABSTAIN_UNVALIDATED_DECLARATIONS;
  uniquement le singleton logique a une étiquette de réponse, jamais physique/causale/postérieure.
L⊆E⊆U est conditionnel aux déclarations : E désigne les états compatibles simultanément dans le modèle **rectangulaire exact et fini**. Les bornes de q(E) sont q(L)⊆q(E)⊆q(U); q(L) avec 2 labels implique ambiguïté même lorsque U\L non vide. Ne pas attribuer une propriété à E vide sauf U vide.
 
MC : échantillonnage d'identités déjà fourni par V3.6.0, invariant à l'ordre, explicite couverture/manques de U et de L; aucune exclusion ou décision sur seule fréquence, aucun posterior/probabilité. Aucun scheduler externe incorporé. C8, C9, C10 candidats : observabilité conditionnelle, metrologie déclarée non vérifiée, acquisition comme séparation sous bornes déclarées (pas d'action/coût). Les paires d'acquisition ne comptent pas les bornes non qualifiées; une enveloppe valide disjointe est une séparation sûre, chevauchement pas preuve d'indistinction. Projection et budgets existants conservés pour legacy; en option certificat, seuil spécifique supplémentaire de 131072 cellules hypothèse×vue×question pour limiter duplication des projections lower/upper; refus explicite, pas échantillonnage silencieux.

## Validation prescrite
Tester legacy byte-exact sortie API/CLI sur catalogues différents, H8 historique et ancien inverse H8, tests natifs/unifiés 324 existants, source et sceaux, invariances domaine, pas de modification du registre/théorie. Réutiliser contrôles S117/S116 indépendants, éventuellement à périmètre exact déclaré. Tests opt-in déterministes, reproductibles CLI/API, H8/SVG optionnel, cas cinq statuts, manque de témoin, future, résolution, dates, exact vs Fast enveloppe disjoint et chevauchant, invalid scope/flag, bool coercition, inclusion non valide numérique/catégorielle, duplicate ids, malformed NaN, bornes fermées et égalité exacte fractionnaire, opt-in cap, duplicate JSON, acquisition, MC coverage, ordre des entrées. Vrai témoin exact ne peut être obtenu d'un MC sans déclaration et bornes exactes. 
Réserve de générateurs nouveaux : au moins 2 familles mathématiques (oscillation signée et convolution signe / bloc, ou autre indépendante) avec prédictions analytiques exactes et enveloppes partielles calculées séparément, include all H, labels par question, observation contrôlée, comparer à oracle E complet indépendant. Paramètres tirés graines fixes déclarées dans script avant exécution; multi-niveaux locaux/cumulés, alias exact, flags gain caché explicitement testés seulement comme contre-exemple hors hypothèses. Aucun taux réel ni qualification physique; accepter un singleton seulement lorsque le théorème logique s'applique. Exécuter les contrôles via route réelle CLI et API et mesurer si le support est strictement déclaré; test budget large et rejouabilité à l'octet. Si anomalie, ne pas promouvoir avant correction.
