> **Candidate courante : [V3.2.3](../TLog_V3_2_3_Universel_Candidate.py)** · [Guide](../GUIDE_V3_2_3_FR.md). V3.2.1 est conservée dans une archive historique indépendante ; le moteur V6.2 ne fait plus partie de l’outil moderne.

> Parent historique [V3.2.0-S55A](../TLog_V3_2_0_Universel_Candidate_S55A.py) ; [guide](../GUIDE_V3_2_0_FR.md). Les expériences restent séparées ; V3.1.0 est gelée pour reproduction. Aucun détecteur physique adopté.

> Référence gelée des campagnes S51–S55 : [TLog V3.1.0](../TLog_V3_1_0_Universel_Candidate.py). Parent V3.0.1 et autres sources historiques conservés. [Guide](../GUIDE_V3_1_0_FR.md).

# Outils autonomes / Standalone instruments

There is **one current standalone candidate** for the two historical measurement families. The thirteen archived source versions remain unmodified; experiments remain outside the single current tool. Le registre [TOOLS.csv](TOOLS.csv) donne le nom original exact, l'empreinte SHA-256, la taille et le statut scientifique de chaque fichier.

| Famille / Family | Version candidate la plus récente / Latest candidate | Vérification / Verification |
|---|---|---|
| Historique Pipeline universel | [V2.6.1 candidate](../TLog_V2_6_1_Candidate_Pipeline_Universel.py) | 49/49 native + 26/26 rapid checks in S45 |
| Historique Blackbox, voie exploratoire | [V7.1 candidate](../Tlog_Blackbox_V7_1_Candidate.py) | 9/9 native + 62/62 separate historical contracts replayed in S45 |
| Universel, référence historique | [V2.5.4](../TLog_V2_5_4_Pipeline_Universel.py) | Frozen previous reference |
| Blackbox, historique | [V3 originale](../Tlog_Blackbox_original.py), [R2](../Tlog_Blackbox_S40_R2.py) | Separate exploratory prototypes |

**Les corrections numériques ne constituent pas une validation universelle de TLog.** La V2.6.1 corrige des problèmes d'échelle de Levina–Bickel sans qualifier tous les voisinages hétérogènes ; la Blackbox V7.1 améliore le rang prudent mais les modèles nuls périodiques présentent encore des anomalies (8/8 sinusoïdes fixes rejetées en S45). Voir [rapport S45](../README_S45.md). Ne pas utiliser comme diagnostic médical ou preuve de phase physique/causalité.

Les deux textes théoriques sont gardés à l'octet près : [original](../TLog_Theorie_Originale.txt), [V2.4](../TLog_Theorie_V24.txt). Les corrections de recherche et les expériences sont **hors** du fichier de l'outil. La V3.0 introduit exclusivement les corrections numériques PCA qualifiées et les fonctions exploratoires S46 explicitement documentées; la théorie originale demeure intacte. The MIT license applies to original material as explained in [license scope](../LICENSE_SCOPE.md); third-party licenses remain unchanged.

## Démarrage / Entry points

Depuis la racine du clone, avec un environnement Python compatible documenté dans le dossier `reproduce/` :

```sh
python TLog_V3_2_1_Universel_Candidate.py --verify
python TLog_V3_2_1_Universel_Candidate.py --selftest-all

```

These commands test software contracts, not performance on fresh subjects or a universal physical theory. Les tests complets avec `--selftest-all` de l'Universel demandent davantage de calcul. Les originaux au format .py.txt peuvent être enregistrés localement avec extension .py, en conservant exactement les octets et l'empreinte documentée.
