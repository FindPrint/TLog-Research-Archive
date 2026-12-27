**Outil moderne unique (candidate logicielle) : [V3.2.4](TLog_V3_2_4_Universel_Candidate.py).** [Guide](GUIDE_V3_2_4_FR.md) · [Archive historique indépendante V3.2.1](S60_H_Transport_Public.zip). Les corrections S62 sont techniques; aucune adoption de détecteur physique.

# TLog / UNIVERSAL_LOG — recherche sur l'information dynamique

[English](README.en.md) · [Index des expériences](experiments/README.md) · [Versions](docs/MONOLITHES.md) · [Historique](CHANGELOG.md) · [Catalogue des fichiers](tools/README.md) · [Comment citer](CITATION.cff) · [Instantanés historiques](docs/RELEASES.md) · [Données et accès](DATA_AVAILABILITY.md) · [Sources et licences](ATTRIBUTIONS.md)

Projet de recherche de TagPrint / FindPrint. État scientifique : **F25-S62 (26 décembre 2026)**. S62 propose V3.2.4, correction du support Theiler F3 D2 et qualification métrologique optionnelle; V3.2.3 est conservée. V3.1.0 demeure gelée. Les anciennes sources et la théorie originale demeurent intègres.

## Commencer ici

| Besoin | Fichier |
|---|---|
| Outil universel de référence historique | [V2.5.4 (.py)](TLog_V2_5_4_Pipeline_Universel.py) |
| **Nouvelle candidate logicielle autonome** | [TLog V3.2.4-S62 (.py)](TLog_V3_2_4_Universel_Candidate.py) · [Guide](GUIDE_V3_2_4_FR.md) |
| Référence gelée des campagnes | [V3.1.0](TLog_V3_1_0_Universel_Candidate.py) |
| Parents historiques S45 | [Universel V2.6.1](TLog_V2_6_1_Candidate_Pipeline_Universel.py) · [Blackbox V7.1](Tlog_Blackbox_V7_1_Candidate.py) |
| Théorie | [Originale](TLog_Theorie_Originale.txt) · [V2.4](TLog_Theorie_V24.txt) |
| Dernier rapport scientifique | [S66](README_S66.md) |
| Audit V4.4.2 | [Rapport](README_AUDIT_V442_FR.md) · [Archive](Audit_V4_4_2_Public.zip) |
| Notes cumulatives | [Corpus public S66](TLog_Recherche_Notes_Cumulatives_S66_Public.md) |
| Campagnes, protocoles, données et codes | [Index des expériences](experiments/README.md) · [CSV](experiments/INDEX.csv) |

V3.2.4-S62 est la candidate logicielle autonome moderne ; V3.1.0 est la référence gelée des campagnes, V3.0.1 restant son parent historique, en un seul fichier Python lisible avec NumPy/SciPy installés. Les versions parentes sont des références historiques; les modes F1/F2/F3 gardent des conventions distinctes quand leurs grandeurs ne sont pas équivalentes. Les campagnes scientifiques, leurs résultats et leurs scripts de rejeu sont distincts de ces moteurs. Les versions historiques restent disponibles à leur emplacement d'origine.

## Démarrage rapide

Depuis la racine d'un clone du dépôt, avec Python 3.11 ou l'environnement historique explicitement indiqué par une campagne :

```sh
python -m pip install numpy scipy
python TLog_V3_2_4_Universel_Candidate.py --verify
python TLog_V3_2_4_Universel_Candidate.py --doctor
python TLog_V3_2_4_Universel_Candidate.py --selftest-unified
python TLog_V3_2_4_Universel_Candidate.py --help-all
```

Ces commandes vérifient des contrats logiciels, pas la validité physique de TLog. Les dépendances et versions nécessaires au rejeu des campagnes ne sont pas toutes couvertes par cette installation minimale ; voir [la procédure de reproduction](docs/REPRODUCTION.md) et les environnements propres aux bancs.

## Question scientifique

La formule historique est `T_log(n,d) = (d−4) ln(n)`, avec n > 1 pour les interprétations usuelles. Les quatre classes théoriques sont C1 (saturation), C2 (criticité), C3 (divergence) et C4 (nul/référence). Les 29 champs, les voies F1/F2 et la candidate Blackbox explorent les tensions et désaccords entre observations, comparés à des témoins, des nuls et des mesures de référence.

La formule, le seuil 4 et la relation entre classes et régimes physiques restent à valider par domaine. À n fixe, la formule n'ajoute pas d'information indépendante de d. Une dimension de courbe, une dimension de nuage, une mesure spectrale et une complexité dynamique ne sont pas automatiquement commensurables. Un rejet de nul n'est pas une preuve de changement physique, ni une preuve de causalité.

**Bilan S45 :** 0/4 critères principaux confirmés sur l'information conditionnelle de C4, pas de gain robuste de transfert sur les sources EMG, gains relationnels locaux sans validation générale de l'ordre latent. Aucune classe C5/C6 ni nouvelle phase d'Ising démontrée. Les corrections numériques des deux candidates sont réelles sur les bancs testés, mais certaines géométries et certains nuls restent insuffisamment qualifiés. Tous ces résultats, y compris les échecs, sont conservés. [Lire les résultats, limites et suite proposée](README_S45.md).

**Bilan S46 :** deux réparations PCA numériques qualifiées, absence de validation du gain conditionnel de C4 en inertiel indépendant, dépendances artificielles par conditionnement et limites du nul oscillatoire. Nouvelle cartographie multi-axes exploratoire, aucune adoption scientifique générale. [Rapport S46](README_S46.md).

**Bilan S47 :** garde numérique de Levina–Bickel, 95/95 tests intégrés, deux bancs de segmentation multi-ruptures non adoptés, relations conditionnelles antagonistes mieux reconnues mais contrôle des fausses alertes/support insuffisant. C4 brute apporte un gain local sur SIMUL sans validation du mécanisme conditionnel. [Rapport S47](README_S47.md).

## Accès aux preuves et reproduction

- [Index par campagne](experiments/README.md) : les archives sélectionnées contiennent protocoles, scripts, rapports et éléments de preuve publics ; le degré de complétude varie. Un rapport historique n'est pas une garantie de présence de tous ses fichiers d'origine.
- [Données et preuves synthétiques supplémentaires](evidence/README.md) : sélection complémentaire à inspecter séparément ; registres [core](evidence/selection_core.json) et [extra](evidence/selection_extra.json).
- [Guide de reproduction](docs/REPRODUCTION.md) : installation, intégrité, tests logiciels, rejeux ; distinguer chaque niveau.
- Les données de participants humains ne doivent pas être republiées sans vérifier la licence, les conditions du producteur et les risques de réidentification. La publication publique de ce dépôt ne confère pas automatiquement un droit de redistribution. Les sources originales et les exclusions doivent être documentées ; une archive publique sélectionnée n'est pas la sauvegarde privée exhaustive.

## Limites, citation et droits

Les travaux sont exploratoires et **non évalués par les pairs**. Ils ne démontrent ni une loi universelle, ni une nouvelle phase physique, ni un diagnostic clinique ni une thérapie. Le dépôt ne dispense pas d'examiner les hypothèses, les unités statistiques indépendantes, les nuls, les résultats négatifs et les familles réservées. Voir [les conditions d'interprétation](docs/INTERPRETATION.md).

Pour citer, indiquer le projet, l'auteur/collectif tel qu'indiqué dans le dépôt, l'URL, la version de l'outil, le numéro de campagne, le commit et le rapport précis. Voir [CITATION.cff](CITATION.cff). Pas de DOI de projet établi ici. Le contenu original dont l’auteur détient les droits est sous [licence MIT](LICENSE), selon le [périmètre explicite](LICENSE_SCOPE.md). Les droits et licences des tiers demeurent applicables à leurs matériaux.

## Historique documentaire

Les anciens liens, les monolithes et les archives conservent leur nom. Le [README historique, audit et inventaire avant cette refonte](docs/historique/README.md) sont archivés ; les originaux sont aussi accessibles dans le [commit S45 avant refonte](https://github.com/FindPrint/TLog-Research-Archive/tree/662cdcced6a635bccededb4d3aa6573d87df2c5d). Voir [CHANGELOG](CHANGELOG.md) pour les jalons, et [les versions des outils](docs/MONOLITHES.md).

**S48 :** le monolithe V3.0.1 reste inchangé. [Rapport S48](README_S48.md) : association contextuelle confirmée sur banc IID construit, pas de causalité universelle ; C4 et ruptures multiples non adoptées, audit de portabilité S45 sans assouplissement des tests stricts.

**S49 :** V3.0.1 reste inchangée. [Rapport S49](README_S49.md) : contradictions conditionnelles temporelles sous hypothèses qualifiées, carte d’identifiabilité et contrôle externe distinct. Les limites des nuls continus et les résultats négatifs sont conservés.

**S50 :** [rapport scientifique](README_S50.md). V3.0.1 reste inchangée. Réanalyse HARTH exploratoire distincte des nouveaux bancs réservés ; séparation des transformations déterministes, de la qualification et de la mesure complémentaire. Les échecs et limites sont conservés.


**S51 :** correction de métadonnées InformationD1, 101/101 tests logiciels, aucune validation spécifique de T_log ni nouveau détecteur physique. Trois lots de preuves publiques et [rapport S51](README_S51.md).

**S52 :** [rapport scientifique](README_S52.md) : qualification individuelle distincte de la couverture conjointe, géométrie des contrastes et contrôle de pondération, acquisition par coût, Ising audité indépendamment, contextes et ruptures, mesures réelles. Aucune adoption scientifique générale ; la référence du gap quantique est invalidée sur trois configurations et l’échec reste conservé. Monolithes inchangés.

**S53 :** [rapport scientifique](README_S53.md). Métrologie, falsification n/d/référence/fenêtre, oracles Ising, acquisition et contextes, ruptures et portabilité. Aucune adoption générale. Diagnostic S45 préservé, workflow historique strict inchangé.

**S54 :** [rapport scientifique](README_S54.md). C4 non spécifique et non transférée sur le banc prospectif ; gain local WISDM, MaxLyapunov F3 à répliquer ; aucune adoption de T_log ou des contradictions. Portabilité AMD non encore qualifiée, tests historiques intacts.

**S55-R1 :** [rapport](README_S55.md). La candidate V3.2.0 et le dossier AMD sont récupérés à l’octet près; la reconstruction des résultats après réinitialisation du cloud est explicitement auditée. Aucune adoption physique ni modification de la théorie. Les expériences restent séparées du monolithe.

**S56 :** [rapport scientifique](README_S56.md). V3.2.0 était la candidate autonome et V3.1.0 la référence scientifique gelée. Nouveau rejeu logiciel 107/107 ; la croissance locale reste distincte d’un exposant tangent. Aucun nouveau détecteur physique n’est adopté. Mesures complémentaires, réserves et limites sont documentées ; les résultats négatifs restent publics.

**S57 :** [rapport](README_S57.md), 134/134 tests logiciels, 5 220/5 220 champs de régression identiques ; V3.2.1 candidate autonome, V3.2.0 parent historique et V3.1.0 référence gelée. Aucun détecteur physique adopté. Les preuves de portabilité et leurs limites figurent dans le rapport.

**S58 :** [rapport](README_S58.md). L’acquisition complémentaire fixe améliore les comparateurs simples à coût égal ; aucun gain spécifique de TLog ni nouveau régime, les résultats négatifs et l’incident/reprise sont conservés. V3.2.1 et la théorie restent gelées.

**S59 :** [rapport](README_S59.md). Lien canonique conditionnel au couplage quartique, métrologie des dimensions fractales et limites de la référence 4; aucun nouveau régime physique. V3.2.1 et la théorie restent gelées.

**S60 :** [rapport](README_S60.md). Refonte logicielle V3.2.2 indépendante, résultats scientifiques et corrections candidates isolés; aucune adoption physique.

**S61 :** [rapport](README_S61.md). Séparation numérique stable, contrat prospectif explicite, audits et tests indépendants; aucune adoption physique.

**S62 :** [rapport](README_S62.md). Correction du support D2 F3; séparation qualifiée opt-in, 158/158 autotests, études indépendantes. Aucune adoption physique.


**S63-P :** [pilote multi-horizon](README_S63_PILOT.md), 180 trajectoires et audit reproductible ; candidate V3.2.4 inchangée et aucune adoption scientifique.


**S64 :** [tomographie multi-horizon](README_S64.md), six volets ; V3.2.4 inchangée, prototype séparé, aucune adoption scientifique. [Reconstitution A](RESTORE_S64_A.md).


**S65 :** [acquisition complémentaire et propagation hydraulique](README_S65.md), mesures physiques et témoin analytique. V3.2.4 inchangée, expériences séparées.


**S66 :** [Géométrie, observation, dynamique](README_S66.md). V3.2.4 inchangée; expériences séparées.
