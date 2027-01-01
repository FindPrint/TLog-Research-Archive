# S110-D — Intégration de l’observabilité C8 dans le monolithe H8

**Statut : candidate logicielle, non validation physique.** Le moteur autonome V3.5.0 rassemble le contrat d’enveloppe conditionnelle, le diagnostic d’identifiabilité de la référence et l’atlas signé dans la route H8 existante. Il ne juxtapose pas trois moteurs d’estimation. Les 29 champs historiques, leur registre, les textes théoriques originaux et les nuls précédents sont préservés. Sans demande explicite `observability`, les sorties H8 restent identiques à la version V3.4.6, à l’identification de version près. Les résultats scientifiques A/B/C restent distincts, comme les campagnes précédentes.

## Identification du fichier opérationnel unique

- Fichier : `TLog_V3_5_0_Universel_Candidate.py` (livré séparément de cette archive de preuves).
- Version interne : `3.5.0-candidate-s110-c8-observability`.
- SHA-256 brut : `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be` ; 1 058 004 octets.
- Parent gelé V3.4.6 : SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`.
- Sceau source et 25 sections vérifiés ; aucun des 393 objets fonctions historiques supprimé ; 386 fonctions historiques inchangées, 7 modifiées pour l’intégration/manifestes/interfaces et 15 nouvelles définitions ciblées.

## Contrats intégrés

- **A : enveloppe d’observabilité C8** sur des nœuds déclarés en coordonnées log-échelle et valeurs exactes, avec budget externe de variation totale (et éventuellement Lipschitz). Les bornes marginales et les signes sont conditionnels aux déclarations. Les extrema en plusieurs points ne sont pas certifiés simultanément. L’absence de support ou de budget n’est pas remplacée par une hypothèse silencieuse.
- **B : identifiabilité et ancrage de référence**. La référence historique 4 est conservée ; des comparateurs R2–R6 et une ancre externe déclarée peuvent être examinés sans substitution. Un coefficient logarithmique libre peut rendre la référence non identifiable. Les intervalles exacts restent conditionnels aux déclarations de provenance, de support et d’indépendance, que le code ne peut certifier matériellement.
- **C : atlas signé** des rapports H8 déjà calculés, par rôle et échelle, avec masques de support/C7/C8 et qualification de l’orientation. Les 29 identités restent distinctes ; aucun classement causal, moyenne inter-ancres, ni calcul de nouveaux estimateurs. L’export SVG ne mesure à nouveau ni les estimateurs ni les nuls. Les nœuds log-échelle externes ne sont pas assimilés aux axes H8 ou à des valeurs estimées automatiquement.

Voir `GUIDE_V350_FR.md` pour les schémas, exemples, règles d’abstention, distinction borne marginale/joint et lecture visuelle. Le JSON fait foi, les SVG sont une représentation dérivée.

## Rejouer la compilation et les contrôles

Dans un répertoire contenant l’archive décompressée et le parent exact (disponible dans la release S104), exécuter :

```sh
python build_candidate.py --parent TLog_V3_4_6_Universel_Candidate.py --envelope components/c8_envelope.py --reference components/c8_reference.py --atlas components/response_atlas.py --integration observability_integration.py --selftest observability_selftest.py --output candidate_neuve.py
python candidate_neuve.py --verify
python candidate_neuve.py --selftest-unified
python candidate_neuve.py --selftest-all
python integration_audit.py --candidate candidate_neuve.py --parent TLog_V3_4_6_Universel_Candidate.py --out audit_neuf
```

La compilation exige l’empreinte exacte du parent et refuse d’écraser un fichier. `evidence/build_replay.json` atteste une reconstruction identique à l’octet et l’identité syntaxique des fragments canoniques. `evidence/integration_audit.json` contient 38 contrôles API/CLI et d’intégrité effectivement exécutés. Huit SVG de l’exemple sont fournis avec le JSON authoritative et leur manifeste ; leur rejeu est identique à l’octet. Les dépendances restent celles du moteur antérieur.

### Révisions et rejeux historiques

La première révision interne R0 (`9588b8a573b4c91b7a947d1c792b0e385074dacc46a2c3e5a6eb0d767087f908`) a été conservée ; R1 améliore uniquement la lisibilité des libellés SVG et la distinction entre intervalle de pente et signe lorsque l’orientation de l’échelle est inversée. `evidence/revision_audit.json` et `evidence/revision_svg.patch` documentent cette modification. Toutes les autres fonctions restent identiques entre R0 et R1 ; les rapports de calcul opt-in ne changent pas. R0 n’est pas une seconde version opérationnelle publiée.

Les suites historiques adaptées sont attribuées explicitement à R0. Le script `prepare_legacy_replays.py` reprend les scripts et fixtures S94/S95/S104 d’une archive S109 épinglée ; les empreintes des sources sont dans `legacy_R0/historical_source_hashes.json`. Pour les reconstituer avec le parent, le prédécesseur V3.4.5 et R0 conservé, exécuter `python prepare_legacy_replays.py --archive archive_S109.zip --parent TLog_V3_4_6_Universel_Candidate.py --prior TLog_V3_4_5_Universel_Candidate.py --candidate R0/TLog_V3_5_0_Universel_Candidate.py --out rejeux_neufs`. Les adaptations de S94 reproduisent l’exact contrat du parent S104 et non les anciennes conditions de refus corrigées en S104. Les adaptations de S95/S104 concernent également les chemins, le métadonnée de version et la liste explicite des fonctions attendues ; aucune réussite historique n’est attribuée à une commande R1 non exécutée.

Le bilan des tests exécutés est dans `evidence/test_summary.json`, les sorties intégrales dans `evidence/`, les résultats des rejeux historiques dans `legacy_R0/`. Des tests supplémentaires indépendants sont archivés dans les volets A, B, C et QA. Une réussite de ces tests démontre une conformité logicielle, sous le contrat testé, et non l’universalité de la loi physique TLog, de la référence 4, d’un changement causal ou d’un diagnostic clinique.
