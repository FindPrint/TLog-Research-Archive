# S95-D — V3.4.2 candidate technique : contrat H8 multiflux

## Décision

Le monolithe autonome V3.4.2 utilise la même entrée `--h8` (alias `--analyze`), le nouveau schéma optionnel `tlog-h8-multiflux-v1`, l'analyse H8 individuelle et le contrat d'alignement S57 existants. Il n'incorpore aucun résultat de S95-A/B/C. Il ne valide ni l'hypothèse H8 comme taxonomie physique ni le seuil 4 universel. Aucune nouvelle formule TLog ni pondération libre n'est introduite.

- Fichier : `TLog_V3_4_2_Universel_Candidate.py`, 967 325 octets, 24 212 lignes.
- SHA-256 : `950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06`.
- Parent V3.4.1 : `38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2`, conservé intact.
- 25 sections, 20 inchangées à l'octet près. 382/387 fonctions/classes antérieures AST inchangées, trois définitions ajoutées (`h8_multiflux_analyze`, `_h8_joint_signed_profiles`, `_h8_multiflux_selftest`), aucune supprimée. Les cinq modifications ciblées concernent l'entrée H8, son aide, l'inventaire des capacités, le manifeste et l'aide principale. Aucun ancien calcul de mesure, d'axe, de normalisation, de TLog ou de nul n'est modifié.

## Ce que le nouveau schéma réalise

1. Exige un préfixe exact et complet, avec groupe, axe physique déclaré, cadence, unité, provenance, disponibilité et rôles communs. L'axe-observable est un rôle distinct de la coordonnée de support. Les acquisitions futures ne sont pas converties ; les slots manquants ou tardifs restent explicitement identifiés, sans compaction.
2. Réutilise les clés rationnelles de l'axe et S57 pour le contrat conjoint sans interpolation. Les avertissements de copies affines ou exactes s'étendent à tous les couples de rôles (ni preuve de fuite, ni preuve d'indépendance).
3. Calcule séparément les 29 estimations typées de chaque rôle sur les fenêtres emboîtées micro/méso/macro ; C1–C8 et le registre historique restent visibles, avec tous les statuts de disponibilité, les quantités directes et les nuls déclarés. Une lecture monoflux continue de produire exactement son rapport historique.
4. Exporte les signes par rôle et champ entre fenêtres, un vecteur contenant tous les rôles (aucune fusion), les orientations de rôles et jusqu'à 128 relations inter-champs explicitement requises. Les signes d'estimateurs ne prouvent pas une cascade temporelle : les fenêtres sont à fin commune et les estimands adaptatifs peuvent changer. Les catégories, supports tronqués et données non estimables ne sont pas transformés en zéros.
5. Expose C7 per-role : rangs marginaux de l'analyse H8 inchangés, ajustement Holm supplémentaire sur toute la famille marginale déclarée, refus conservés au dénominateur. Il n'existe ni distribution nulle inter-flux automatique, ni test calibré de concordance des signes. C8 déclare la qualification métrologique numérique, mais aucune propriété physique, synchronisation réelle, indépendance ou provenance n'est vérifiée.

## Vérification

La vérification de scellement, des deux textes, des sections et du registre réussit. `--selftest-unified` passe 225/225 contrôles, dont 17/17 fixtures intégrées propres à S95 (support, copies, profils, refus, invariance du suffixe et préservation de la référence 4). Les essais sur fichier isolé utilisent les deux entrées publiques ; aucun fichier historique n'est nécessaire au programme autonome. Les campagnes synthétiques et leurs critères statistiques restent externes.

Le test logiciel complet passe **274/274** : 49 natifs, 24 rapides, 9 F3 et 192 extensions. Les essais externes S95 passent **418/418** ; le contrôle indépendant du backend natif conjoint passe **11/11** ; la réexécution des vérifications S94 (chemins historiques et propriétés de tension intégrale) passe **1581/1581** sur ce même fichier candidat. Les 27 interfaces historiques et les deux textes théoriques demeurent cohérents. Les résultats du candidat antérieur ont été écartés lorsque le fichier sur disque a changé pendant un calcul : seul ce SHA final a été vérifié et paqueté.

## Limites et conclusion

Le contrat est volontairement restrictif : un membre incomplet ou mal aligné refuse la qualification de tout le préfixe conjoint. Les rapports de flux partiels restent accessibles indépendamment par les routes historiques H8/S57 ; il n'y a pas de sélection d'intersection favorable. Des paramètres de support internes peuvent varier d'une fenêtre ou d'un flux à l'autre, et l'on ne peut pas interpréter les signes comme des transitions indépendantes. Les valeurs de référence et données externes restent des déclarations de l'utilisateur, potentiellement fausses. Les seules disponibilités numériques examinées sont celles des slots déclarés et des points d'échelle S94 ; le contrat n'atteste pas une disponibilité historique des mesures directes, références et nuls externes de H8. Une valeur future masquée dans les slots passés avec fausse provenance est impossible à identifier par ce seul contrat. L'ajustement de Holm n'établit pas la validité des rangs approximatifs IAAFT ni l'échangeabilité supposée.

Le choix scientifique de conserver C1–C8, les 29 champs, les nuls et les modèles reste intact. En revanche, aucune capacité prédictive, causale, physique ou universelle n'est démontrée par ces essais logiciels. Les résultats S95-A/B/C détermineront indépendamment la valeur scientifique des nouvelles pistes. V3.4.2 est une candidate technique distincte, **pas une validation physique**.
