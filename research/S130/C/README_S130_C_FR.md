# S130-C — Acquisition conditionnelle multi-question à coût déclaré
**Conclusion.** Un mélange d'interventions orientées peut être plus utile qu'une mesure directe systématique lorsque l'instrument direct est de faible résolution; Monte-Carlo n'est pas systématiquement supérieur à un plan exact. Aucun résultat ne justifie une causalité automatique ou une référence dimensionnelle universelle.

## Dispositif
48 groupes indépendants (12 CAL, 24 HELD, 12 stress), 16 états par groupe. Motifs N (aucune arête), F (X→Y), R (Y→X), B (boucle simultanée), récupération r=.25/.75 et orientation de l'instrument g=±1. On impose une distribution passive commune Z : les exogènes dépendantes E=(I-B)Z rendent tous les motifs compatibles avec le même profil passif. En intervention randomisée déclarée do(X), la pente de Y identifie l'arête X→Y dans ce SCM; le contraste retardé vaut r fois cette pente. Aucun lien de ce r avec le temps passif n'est présumé. Les bras utilisent quatre lectures et des erreurs instrumentales indépendantes. Les cinq questions sont direction, boucle, récupération, orientation, joint (direction×r×g). Les réponses restent distinctes.

Le planificateur ne connaît pas l'état vrai. Au plus 12 lectures et 7 unités de coût d'acquisition (convention expérimentale non monétaire, distincte du temps CPU); neuf politiques, dont exact et MC4/8 sur candidats encore compatibles. Chaque tirage MC dépend du groupe/étape et non de l'état latent. Les tirages ne servent jamais à exclure un candidat du catalogue réel. Les contraintes sont ensuite exactes: U possible, L intersection exacte des boîtes déclarées, K contenance intégrale des intervalles observés. Attention: L n'est pas K; K ne prouve pas que les boîtes décrivent réellement le monde. Une réponse exige U projeté singleton et K/L présents. Les catalogues déclarés incomplets restent sans réponse avec UNKNOWN. Rôles C8/C9/C10 candidats (identifiabilité/métrologie/acquisition), non nouvelle classification physique. Les 29 champs, C1–C8 et R=4 du monolithe restent intacts. Pas de F3 sur ces quatre lectures; l'identité de l'observation commune vaut cependant pour *toute* fonction déterministe du même signal passif.

## Résultats réservés
|Politique|Joint correct/384|Fausse réponse joint|Coût moyen|Lectures|
|--|--:|--:|--:|--:|
|OBS|0|0|1|4|
|FIX_DIRECT|12|0|7|12|
|FIX_MAIN|31|0|6|12|
|RANDOM|12|0|6.54|12|
|EXACT|47|0|6|12|
|MC4|42|0|6.10|12|
|MC8|51|0|6.03|12|
|MC8_DUP|58|0|6.04|12|
|MC8_PRIOR|33|0|6.02|12|

Tous les 384 états vrais restent possibles. Intervalles simultanés bootstrap groupé stratifié, 10 000 répétitions, 3 contrastes (98,333%): MC8–FIX_MAIN +5,21pp [1,82;8,59], EXACT–FIX_MAIN +4,17pp [2,60;4,69], MC8–EXACT +1,04pp [−1,30;4,17]. 2/3 portes passées, pas de supériorité MC sur exact. Large abstention (MC8 333/384); les questions partielles peuvent être mieux résolues (direction 66/384, boucle 70/384, récupération 58/384, orientation 67/384). Les 29 champs ne sont pas comparés dans cet essai; le déficit est d'identifiabilité et non de choix d'estimateur.

**Pourquoi?** En contexte wide, T direct a une demi-largeur instrumentale de .18 > rayon modèle .06. K est alors impossible même lorsque l'intersection L existe. Le contraste retardé XT/YT, de meilleure résolution, contient conjointement l'arête et la récupération lorsque l'arête existe. EXACT fait 16/96 réponses jointes contre 0/96 FIX_MAIN (MC8 18/96); il remplace T par XT/YT. Sur les autres contextes: nominal EXACT=18/96 et FIX_MAIN=18/96, missing=13/96 chacun, outer=0/96 chacun (bornes rapides externes ne produisent pas de K). Les états N ne permettent aucune réponse joint certifiée parmi ces politiques: le gain retardé est nul quel que soit r et g; un étalon G supplémentaire est nécessaire avec le budget actuel. C10 n'est donc pas un poids universel mais le choix de mesure qui lève une ambiguïté précise. Les variantes MC8_DUP et MC8_PRIOR changent les choix même si les mises à jour U/L/K sont invariantes à la représentation des candidats; résultats secondaires, pas d'adoption du meilleur après coup.

## Falsifications / limites
- Orientation cachée inversée: MC8 produit 6/48 faux joints, EXACT/FIX_MAIN 5/48. Dépendance exogène modifiée par intervention : 8/48 faux joints pour chacun. La randomisation ne suffit pas si l'intervention modifie d'autres variables non déclarées. Un certificat conditionnel n'est pas une validation métrologique indépendante.
- Hors catalogue r=.5: aucun état vrai présent par construction, aucun joint certifié pour les trois politiques. Cela ne garantit pas de détecter toutes les classes omises.
- Catalogue explicitement incomplet: UNKNOWN conservé, zéro réponse. Ne jamais confondre abstention et absence réelle de mécanisme.
- Enveloppe statistique obtenue par maximum sur toutes les actions et tous les états d'un groupe CAL (rang 12/12, alpha=.1). 22/24 groupes HELD couverts, 2/12 stress. Échangeabilité des contextes différents non établie, donc ce résultat est descriptif; ce n'est ni garantie de contenance K ni intervalle causal.
- Mesures passives et interventionnelles séparées; le module inverse V3.6.4 vérifie seulement les intervalles déclarés et renvoie causal_inference=NOT_ESTABLISHED. Le causal conditionnel est une vérité du SCM synthétique, pas un contrat causal physique ajouté au monolithe.

## Rejeu
```bash
sha256sum -c GEL_PROTOCOL.sha256
sha256sum -c RUN.sha256
python run.py --core /chemin/TLog_V3_6_4_Universel_Candidate.py --output evidence_replay.json
python analyze.py --evidence evidence_replay.json --output summary_replay.json
python audit.py --core /chemin/TLog_V3_6_4_Universel_Candidate.py --evidence evidence_replay.json --summary summary_replay.json --output audit_replay.json
cmp evidence.json evidence_replay.json
cmp summary.json summary_replay.json
cmp audit.json audit_replay.json
```
La source gelée V3.6.4 SHA-256 d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d est incluse dans le ZIP privé; le ZIP public contient uniquement données synthétiques, résultats, code et documentation. 
