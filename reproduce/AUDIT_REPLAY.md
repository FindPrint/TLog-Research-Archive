# Contrôle indépendant du dispositif public (24 décembre 2026)

Point de départ : clone public de `FindPrint/TLog-Research-Archive`, commit `662cdcced6a635bccededb4d3aa6573d87df2c5d`. Les contrôles ont été réalisés dans des espaces neufs et distincts, en ajoutant les outils de publication au clone; les originaux du commit n'ont pas été modifiés. Linux x86_64, CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0, un seul fil BLAS, `PYTHONHASHSEED=0`.

| Contrôle indépendant | Résultat |
|---|---|
| Intégrité du snapshot historique | 74 fichiers publics, 5 545 membres d'archives (manifestes internes exclus) |
| Vérification de l'extension des preuves synthétiques | 9 522 membres (5 545 + 3 977), SHA-256 et CRC conformes |
| Bootstrap S45 original | 573 membres et 4 sources figées, 7 manifestes internes conservés séparément |
| Bootstrap S45 + supplément | 4 550 membres et 4 sources figées, 13 manifestes conservés |
| Vérificateur adversarial | 3 méthodes de test (sous-tests multiples), en mode normal et Python -O |
| V2.6.1 Universel | `--verify` réussi; rapide 26/26, complet 49/49 (199,33 s) |
| Blackbox V7.1 | 9/9 self-tests |
| C4 exact analytique | SHA-256 `8370d0ab62fd1d5be0bd31a6365bc67c425096d7d563a58e9939690403b167dc` |
| Contrat analytique relationnel | `506d56153133bb2829695b62482781aa8078f7c9f90e7d53b5ac71c4bb03ef50` |
| Blackbox 192 panneaux sauvegardés | `1b90af141ccc35fb770671743b81a2aacb2d25fbe82931008ede4c8d0bbd4b16` |
| Banque synthétique rapide, helpers recalculés | `a4c2d03a6f13a8ca0d10d2fe959cfeb3d42f6c01ccad6bf7d333de8bbb7c913a` |
| Banque synthétique rapide, rangs recalculés | `b46d478dd5262e445f5bd4a75df8d712a1aee639fa2485523dfcefb3e2981773` |
| Trajectoire temporelle `white_00` recalculée avec 60 nouveaux substituts (3×20) | `1b9e769dd37b88efadfd44af74bdffb1bda6c72de0763fc16425e15fc36eaafc` |

Les 18 roues CPython 3.12/Linux x86_64 ont été téléchargées, validées par CRC, hachées, puis installées dans un environnement virtuel neuf avec `pip --no-index --require-hashes`. `pip check` n’a trouvé aucune dépendance cassée. Un second smoke complet dans cet environnement neuf a réussi, avec les mêmes six empreintes, les 26/26 tests rapides natifs et 9/9 Blackbox. Ce contrôle n’est pas un verrou de système d’exploitation, ni une validation sur d’autres plateformes.

Les six fichiers analytiques/synthétiques ci-dessus ont reproduit l'empreinte des résultats archivés. Le dernier calcule réellement les 29 champs, les fenêtres et les modèles nuls à partir de la trajectoire générée, plutôt que de seulement relire les statistiques. Il s'agit d'un **rejeu** des graines déjà scellées, non d'une nouvelle réserve scientifique.

Les longues banques synthétiques n'ont pas été rejouées intégralement dans ce contrôle de publication. Les données réelles ne sont pas acquises dans ce smoke test. Les auto-tests, les contrôles d'intégrité et les rejeux ne constituent pas une validation de la théorie physique ni une preuve de généralisation. La CI publique est proposée; son exécution sur les runners GitHub n'a pas encore été observée dans ce contrôle.
