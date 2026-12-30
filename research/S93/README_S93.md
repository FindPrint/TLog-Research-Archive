# S93 — W : fenêtre, pondération, support et mesure logarithmique

**Statut:** expérimentation contrôlée, synthétique, non confirmatoire. V3.4.0 (S91) gelée, SHA-256 `e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e`. V3.2.5 historique active inchangée; théorie originale/H8 intactes. Les réserves sont distinctes par groupes et graines, mais les gels pré-HELD sont locaux (pas de dépôt distant pré-HELD). Aucune conclusion clinique ou loi universelle.

## Résultats

| Volet | Résultat | Décision |
|---|---|---|
| A — fenêtre/échelle | 840 batteries F3 de 29 sorties, 360 DEV/480 HELD. À durée fixe, n96→384 modifie 2482/2688 champs comparables; à n fixe, durée1→4 modifie 2519/2688. Tlog avec ln(w/w0) et ln(n) donne mêmes prédictions à l'arrondi près à horizons fixes après standardisation. Intégrale descriptive LR à cadence fixe Brier .199974 vs simple .210873, mais ET .189100 vs .179762. | Lecture d'échelle utile pour métrologie; pas de supériorité générale. |
| B — pondération non supervisée | 96 mondes HELD, 1344 batteries DEV/CAL/HELD. LR complémentaire poids géométriques .214925 vs égal .242142 (gain .027217, IC95 [.01056,.04463]), simple .128227. ET invariance exacte à tous poids strictement positifs. C7 9/48 FP pour LR géométrique complémentaire. 0/2 portes. | Ne pas moyenner/fusionner les ancres; poids dérivés seulement, pas de poids universel. |
| C — information, couverture, rang | 640 batteries au total, 64 mondes HELD ×5 vues; 192 vues communes. Brier Tlog original .132388, T(n_eff) .145119, T×couverture .137687, T×rang .128252 (IC gain incluant zéro), T×w_info .213636. 0/4 modifications franchissent la porte. | C8 : conserver diagnostics distincts. Aucun poids dans la formule. |
| D — mesure logarithmique | 4097 assertions, 512 grilles irrégulières, rejeu exact. Les subdivisions changent les 512 moyennes naïves mais préservent l'intégrale. d=4 constant, chute→hausse et hausse→chute donnent tous un net nul. | w_i=Δln b_i est un poids d'intégration sur un axe d'échelle déclaré; conserver les contributions signées et leur ordre. Pas une validation de 4. |

Les suites temporelles et transversales doivent déclarer axes, support et unités; une échelle physique n'est pas un décompte. Les 29 estimateurs, C1–C6, C7 nuls et C8 observabilité restent distincts. Ne pas moyenn­er les estimands hétérogènes. Le calcul d'une quantité dérivée des entrées ne crée pas d'information indépendante. Les poids et le support n'identifient pas les dimensions cachées.

[Annexe théorique candidate W](../../theory/TLog_Annexe_w_Candidate_S93.md) · [Archives et empreintes](ASSETS.md).

## Suite proposée

1. Test technique d'un contrat d'échelle explicite (`w_obs`, `b/b0`, `n`, cadence/résolution et masques) sans ajouter de moteur ni changer la formule.
2. Mesurer un véritable flot physique et indépendamment sa géométrie, sur nouvelles réalisations et interactions déclarées, et vérifier les signes locaux et leur cumul. Distinguer la forme canonique logarithmique, les alternatives puissance/saturation et l'hypothèse 4.
3. Poursuivre la piste C3 de S92 en comparant InformationD1 seule au groupe de cinq, aux modèles simples, aux masques, aux groupes concurrents appariés en support/rang effectif et aux nouvelles acquisitions, plutôt qu'au seul hasard. Aucun passage de S92 en preuve de criticité.
4. Si les conditions ne sont pas réunies, abstention C8. Ne pas intégrer un w ajusté pour sauver un domaine.
