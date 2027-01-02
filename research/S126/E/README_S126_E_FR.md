# S126-E — pont externe des 29 estimateurs qualifiés vers le catalogue exact / MC

## Verdict

Prototype reproductible : les valeurs effectivement calculées par V3.6.3 ont été compilées sans moyenne et sans attribuer automatiquement une classe, dans un catalogue conditionnel aux générateurs connus. L'augmentation du nombre d'estimateurs échoue ici à améliorer le diagnostic : les contraintes de support et de calibration simultanée en groupes indépendants sont déterminantes. **Aucune modification du moteur, aucune promotion scientifique.**

84 groupes synthétiques (24 DEV, 36 CAL, 24 HELD) ; deux flux par groupe, chacun vu sur préfixes 64/128. 336 batteries +4 pour le témoin gap, soit 340 batteries F3 et 9 860 champs historiques. 116 coordonnées typées des 29 estimateurs, et 12 témoins directs (étendue, lag1, médiane des différences absolues). Chaque famille déclarée fournit un groupe de calibration, indépendant des réserves. Les classes C1/C2/C4/C6 sont des étiquettes ex ante des générateurs, pas un diagnostic physique ; C3/C5 ne sont pas testées dans ce prototype.

## Enveloppe statistique et qualification

Le support stable est choisi uniquement sur DEV. Un groupe CAL est réduit à son score maximal de non-conformité à l'enveloppe DEV (pas une moyenne d'ancres). Les champs numériques gardent valeurs signées et unités natives, catégories gardées, masque inconnu distinct. Une absence, nouvelle catégorie ou différence sur étendue nulle donne score infini. Le rang 8 sur 9 CAL à alpha=.2 fixe une enveloppe conditionnelle à l'échangeabilité. Les bornes numériques sont arrondies extérieurement, avec vérification rationnelle. Ne jamais prendre ces enveloppes empiriques comme contraintes physiques certaines ; le moteur exact compare les rectangles déclarés. La déclaration de complétude du catalogue reste false.

| Vue conjointe HELD, 24 groupes | DIRECT | 29 | UNION |
| --- | ---: | ---: | ---: |
| Enveloppes finies CAL (sur 4 familles) | 4 | 2 | 2 |
| Vraie famille non exclue | 22 | 22 | 22 |
| Singleton correct | 17 | 0 | 0 |
| Singleton faux | 1 | 0 | 0 |
| Ambigu | 5 | 24 | 24 |
| Aucun candidat | 1 | 0 | 0 |
| Support non résolu | 0 | 24 | 24 |

Les AR rapide/lent n'ont pas de borne finie CAL dans 29 et UNION : ils restent toujours non exclus faute de qualification. Le 22/24 de couverture de rang dans ces deux colonnes inclut 12 groupes **vacuement couverts** par les enveloppes non bornées. Il ne correspond ni à 22 diagnostics fiables ni à une calibration physique. Parmi les 12 groupes de familles à enveloppe finie, 10/12 ont leur score couvert. DIRECT 22/24 est également insuffisant pour une affirmation générale avec seulement 24 groupes, mais permet plus de distinctions sur ce banc. Le catalogue MC garde les mêmes ensembles exacts ; ses trois tirages peuvent manquer des lignes sans les exclure et sans posterior.

Le fichier de requête externe ne reçoit aucune vérité HELD : la signature et le catalogue gelé sont les seules entrées. La vérité est réassociée séparément pour l'évaluation. Les étiquettes déclarées, métadonnées, valeurs par rôle/échelle et masques d'indisponibilité sont conservés. Stress gap, futur non décodé, hors enveloppe, catalogue amputé, duplication et appartenance inconnue conservés, unité incorrecte refusée. Un catalogue hors enveloppe (témoin DIRECT) refuse toutes les hypothèses, sans conclure une nouvelle classe universelle.

## Marge d'incertitude

La marge de mesure est inconnue ici. Le supplément séparé utilise exclusivement les rayons hypothétiques 0, 1% et 10% de l'étendue DEV globale de la même coordonnée, pas une résolution instrumentale ni un intervalle de confiance physique. La marge signée est calculée par champ et en unité propre. La possibilité signifie intersection non vide des intervalles avec les rectangles déclarés ; la contenance complète signifie toutes les coordonnées qualifiées intégralement contenues (pas une preuve de mécanisme).

| Rayon hypot. | DIRECT vrai possible | DIRECT vrai entièrement contenu | 29/UNION vrai possible | 29/UNION vrai entièrement contenu |
| --- | ---: | ---: | ---: | ---: |
| 0 | 22 | 22 | 22 | 0 |
| 1% | 22 | 11 | 22 | 0 |
| 10% | 24 | 6 | 24 | 0 |

Élargir les intervalles ajoute des possibilités mais diminue la contenance complète : 24/24 possibles à 10% **n'est pas** une amélioration de la preuve. Dans 29/UNION, les 24 vues restent ambiguës et non résolues à tous les rayons. 35 736 contrôles rationnels, rejeu exact. Ne pas choisir a posteriori le rayon qui « sauve » une hypothèse.

## Reproduction / preuves

- PROTOCOL_S126_E_FR.md, GEL_PROTOCOL.sha256 : protocole primaire.
- PROTOCOL_MARGIN_FR.md, GEL_MARGIN.sha256 : supplément de sensibilité, distinct.
- bridge.py : exécution sur la V3.6.3 gelée ; les cinq fichiers JSON de sortie sont reproduits à l'octet près.
- audit_bridge.py : 24 851 assertions indépendantes sur calibration, champs/masks, arrondis, ensembles HELD et MC ; audit de la sortie CLI réelle identique à JSON de l'exemple.
- margin.py : sensibilités et marges exactes, archive evidence/margin.json.
- audit_rank.py : 69 assertions indépendantes sur le banc de rang racine (24 cellules, 6 multi-échelles).
- audit_B.py : 382 660 assertions indépendantes sur les 16 000 lignes et 25 600 lignes MC du banc B, 100/160 cellules agrégées ; ne réajuste pas le générateur. Les données B restent dans l'archive B ; E ne les republie pas.

Depuis la racine de la recherche :
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s126/E/public/bridge.py --parent s125/E/public/TLog_V3_6_3_Universel_Candidate.py --output /tmp/replay_s126e
    python s126/E/public/audit_bridge.py --run /tmp/replay_s126e
    python s126/E/public/margin.py --run /tmp/replay_s126e

Tous les fichiers E sont synthétiques ; aucune donnée individuelle réelle ni source tierce. Zéro nouveau résultat physique universel, zéro déplacement de la référence 4.
