# S118 — audit de la lignée Simulation-tlog
## Périmètre et provenance
Source : [FindPrint/Simulation-tlog, commit c9ff4a3](https://github.com/FindPrint/Simulation-tlog/tree/c9ff4a3e1099bb64e37279bf0028096688030f7b). Archive GitHub en lecture seule : 42 583 446 octets, SHA-256 a335482ff83b6afe2fd1b2d78ff075a8fe733b810384b47d1699be17fa854904 ; CRC valide. 50 fichiers : 24 notebooks, 24 PDF et 2 fichiers documentation/licence ; 53 005 067 octets décompressés. Les notebooks ne sont pas exécutés et les PDF ne sont pas des preuves indépendantes de reproductibilité. Aucun original modifié, aucune redistribution de code ou de données historiques.

Les 12 paires sont Bio-ising2d, BioCancer, Climat, Cosmo, Ising classique, Ising quantique, Molécule, OWID, pharmacovigilance nommée VAERS, Printing, SOUND_LOG et Finance. Onze paires ont le même texte de cellule de code après neutralisation du seul choix MODE ; SOUND_LOG comporte aussi des différences de dépendances et de présentation. Il ne s'agit donc pas de 24 algorithmes indépendants. Les versions Fast/Robust sont déjà dans les mêmes sources ; les PDF conservés restent utiles comme traces historiques.

Rejeu statique : récupérer l'archive publique épinglée, puis exécuter :
```
python audit_simulation.py repo.zip inventaire.json
```
Le programme refuse toute autre empreinte ; aucun notebook exécuté. Le JSON regroupe les deux modes et donne les empreintes, les décomptes et les lignes des témoins ; deux sorties exactes ont été obtenues.

## Ce qui peut enrichir TLog
1. **Effort de calcul à plusieurs niveaux** : Fast pour cribler, Robust pour confirmer ; fixer les coûts, comparateurs et questions avant la réserve. Les anciens modes changent simultanément plusieurs options (réalisations, fenêtres, statistiques). Ils ne représentent pas nécessairement le même estimand. Un criblage ne peut exclure une hypothèse compatible sans justification robuste.
2. **Quatre questions historiques explicites** : Q1 extrêmes, Q2 voisinage d'une transition, Q3 flux discriminants, Q4 évolution interne. Les états de support, la direction de l'effet, l'échelle d'observation, les incertitudes, le contexte causal et les groupes doivent accompagner chaque réponse. Pas de score global utilisé comme dimension.
3. **Flux interprétables** : dans SOUND_LOG, l'analyse par fenêtre emploie RMS, kurtosis, crest factor, centroïde et énergie HF. Ces mesures sont des représentations d'un flux et non des capteurs indépendants en soi. Les défauts physiques doivent être déclarés séparément des scores construits.
4. **Simulation et acquisitions complémentaires** : Ising classique et le modèle quantique à champ transverse via couplages Suzuki–Trotter, représenté par une grille 2+1 à pas imaginaire fini, fournissent des paramètres contrôlés. Les chaînes MCMC ne sont pas des chronologies physiques ; les contrôles sont déclarés comme tels. Les nouvelles simulations sont des adaptateurs expérimentaux externes, pas des moteurs ajoutés.
5. **Cartographie des 29 entrées** : tester les estimateurs séparément, leurs familles et combinaisons, sans fabriquer de moyenne dimensionnelle. Comparer coût, support, stabilité, effet signé et apport conditionnel, avec C7 nuls, C8 identification, C9 calibration et C10 acquisition/transport en propositions fonctionnelles.

## Défauts à ne pas importer
- Dans les 24 sources, Q4 accumule des valeurs absolues `effects` et en calcule la moyenne pour remplir des colonnes d'estimateurs. Exemple : [Ising classique, cellule run_four_questions](https://github.com/FindPrint/Simulation-tlog/blob/c9ff4a3e1099bb64e37279bf0028096688030f7b/ModeFast_Copie%202%20de%20ising%202D-1.ipynb), lignes de cellule 310–353. Le flux brut est coupé en deux et le même effet est réattribué à plusieurs colonnes. Ce n'est pas une étude des réponses individuelles ni une démonstration d'hystérésis. S118-D teste ce type de perte séparément, sans prétendre reproduire la campagne historique.
- Neuf pipelines comportent une fonction `scan_seuil_critique`. Rechercher un seuil sur les données d'évaluation et agréger des séparations ne constituent pas une validation indépendante. Concaténer des fenêtres sélectionnées ou chevauchantes peut créer une pseudo-chronologie et une pseudo-réplication. Plusieurs pipelines proposent des axes dérivés des mêmes variables que les flux : étude descriptive, pas prédiction d'une cible indépendante.
- Les lectures contenant un remplissage rétrospectif (`.bfill`) ne sont pas causales à la date de décision. Même hors ordre temporel, calibrations, seuils et sélection des variables doivent être établis sur développement uniquement.
- [Notebook nommé VAERS](https://github.com/FindPrint/Simulation-tlog/blob/c9ff4a3e1099bb64e37279bf0028096688030f7b/ModeFast_pharmacovigilance_VAERS_Tlog.ipynb) : le code interroge l'API `drug/event.json` et filtre le nom d'un produit, non un endpoint vaccinal. Aucun résultat causal ni conclusion médicale n'est repris ; les données ne sont pas redistribuées.

## Relation avec le monolithe actuel
V3.6.0 candidate (S117) conserve l'interface H8, contrat conjoint `axis`, `target`, `controls`, `fluxes` de `h8_multiflux_analyze`, profils signés et catalogue inverse fini. L'analyse par question n'est pas un label de régime ; les quatre questions descriptives Q1–Q4 ne sont pas identiques aux questions inverses I1–I4 du catalogue. La qualification C8–C10 est distincte des propriétés physiques C1–C6.

S118 évalue ces idées avec le monolithe gelé : aucune fusion des douze notebooks, aucun déplacement de la référence 4, aucune promesse de supériorité des 29 sur un comparateur physique ciblé. L'intégration éventuelle doit passer un contrat spécifié et des tests indépendants.
