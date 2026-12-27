# S69 — preuves et téléchargements

[Rapport](README_S69.md) · [SHA-256](ASSETS_S69.sha256) · [JSON](ASSETS_S69.json)

Les six archives et le manifeste ont été publiés, téléchargés et vérifiés à l’octet dans la [release S69](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/s69-decisive-evidence). Le tag vise exactement le [commit S69](https://github.com/FindPrint/TLog-Research-Archive/commit/95c7def38a7f586e9b3390aed33bfc9edb64344a). Les ZIP restent hors du Git courant et ne sont pas requis par le monolithe.

| Axe | Archive publiée | Octets | Fichiers | Résultat | Rejeu |
|---|---|---:|---:|---|---|
| A_metrology | [S69_A_Metrology_Public.zip](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s69-decisive-evidence/S69_A_Metrology_Public.zip) | 6596529 | 65 | Aucun FPR global 5 % certifié; 0 alertes sous nuls et alternative | 2 groupes exacts |
| B_geometry | [S69_B_Geometry_Dynamics_Public.zip](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s69-decisive-evidence/S69_B_Geometry_Dynamics_Public.zip) | 3725798 | 185 | Contre-exemple géométrie/dynamique; aucune adoption | 4 groupes géométriques + 2 dynamiques exacts |
| C_scale | [S69_C_Scale_Public.zip](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s69-decisive-evidence/S69_C_Scale_Public.zip) | 1772985 | 16 | Lois imposées 12/12; 0/60 duels OU; pas de validation physique | 5/5 preuves exactes |
| D_decisive | [S69_D_Full.zip](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s69-decisive-evidence/S69_D_Full.zip) | 57177242 | 626 | 0/3 portes; qualification géométrique échouée | 8 groupes/8 nuages rejoués; 7 011 contrôles d’inférence |
| E_horizons | [S69_E_Horizons_Public.zip](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s69-decisive-evidence/S69_E_Horizons_Public.zip) | 1569304 | 19 | 0/4 portes; aucun gain confirmé | 7/7 preuves exactes |
| V_review | [S69_V_Independent_Audit_Public.zip](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s69-decisive-evidence/S69_V_Independent_Audit_Public.zip) | 28882 | 30 | A–E recomputés; limites et résultats négatifs conservés | rejeux et audits partiels indépendants décrits |

**Qualification inter-banc S69-C (audit indépendant) :** des graines entières se recouvrent entre le banc des lois et le banc OU (36 loi DEV / OU DEV, 18 loi DEV / OU HELD, 24 loi HELD / OU HELD). Dans chacun des deux bancs, DEV et HELD sont disjoints et les modèles sont séparés. Les deux bancs ne sont pas conjointement indépendants et ne doivent pas être regroupés pour une inférence. L’archive C originale reste inchangée; aucun nouveau critère ni recalcul post-hoc.

**Qualification S69-B :** tri, bruit et projection réutilisent le seuil de la permutation DEV; ce ne sont pas des nuls spécifiques. Les effectifs faibles et seuils empiriques n’attestent pas 5 % de fausses alertes globales.

**Qualification S69-D :** le stress temporel λ=0 est orthogonal et non IID; la correction résiduelle DEV n’est pas imbriquée au deuxième niveau. Ces limites ne sont pas effacées par le gel ni la réussite des contrôles logiciels.
