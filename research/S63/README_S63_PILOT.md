# S63-P — Pilote expérimental multi-horizon bidirectionnel

**Décision :** voie exploratoire séparée ; V3.2.4 et les deux textes théoriques restent strictement intacts. Aucune amélioration scientifique des 29 estimateurs adoptée. L'architecture de mesure multi-horizon mérite une confirmation prospective mieux ciblée.

## Contrat de mesure
Trois fenêtres de passé imbriquées finissant à la coupure exclusive : 64, 128, 512 slots. Le prototype accepte aussi des fenêtres disjointes (récente courte, intermédiaire antérieure, longue antérieure), et fournit les six orientations descriptives entre trois fenêtres. Elles ne sont ni indépendantes ni causales. Chaque différence compare uniquement le même champ disponible, pas des grandeurs incommensurables. La durée physique est distincte du compte d'acquisitions et requiert une cadence/provenance déclarées. Le prototype refuse les fenêtres non observables ; les données futures ne sont jamais converties ni transmises aux estimateurs. Les sorties F1/F2/F3 restent les lectures historiques descriptives, sans modification de leurs seuils. 18/18 contrôles DEV sur les deux batteries ; 9 appels de routes F1/F2/F3 (3 fenêtres chacune) et 9 rejeux avec suffixe empoisonné exacts, JSON strict. Les budgets de nuls F2/F3 sont volontairement trop petits pour une affirmation statistique : smoke technique seulement. Aucun code d'analyse prédictive n'est intégré à la candidate.

## Banc gelé : 180 groupes, 90 DEV et 90 HELD
Six familles synthétiques indépendantes : IID, AR(1), changement persistant, impulsion transitoire, dérive, processus mixte lent/rapide. Préfixe de 512 acquisitions, horizons futurs 32/128/256 acquisitions ; cible = signe de la moyenne future. Les labels ne sont pas des régimes physiques et les horizons ne sont pas des répétitions indépendantes. 1 080 batteries, 31 320 champs bruts, 132 modèles et 11 880 probabilités HELD ; 540 labels reconstruits depuis la série exacte et 2/2 batteries de groupes (AR DEV, mixte HELD) rejouées intégralement, les 132 modèles réajustés avec prédictions et métriques identiques. Les paramètres, graines, critères, code gelés sont dans l'archive. Les séries ont été régénérées séparément de l'extraction depuis les graines gelées (180×768 observations, toutes synthétiques), puis contrôlées contre chaque label archivé.

| Modèle / entrée | Court futur 32 | Intermédiaire 128 | Long futur 256 |
|---|---:|---:|---:|
| Logistic, fenêtre 64 | .18982 | .21359 | .23555 |
| Logistic, fenêtre 128 | .19692 | .22819 | .23106 |
| Logistic, fenêtre 512 | .20598 | .20154 | .19393 |
| Logistic, toutes fenêtres simples | .19902 | .20098 | .21814 |
| Logistic, +29 natifs | .23529 | .30647 | .27997 |
| Logistic, +29 F3 | .23058 | .25831 | .25549 |
| ExtraTrees, fenêtre 64 | .20312 | .21807 | .22892 |
| ExtraTrees, fenêtre 128 | .20702 | .21618 | .22328 |
| ExtraTrees, fenêtre 512 | .20707 | .21059 | .20810 |
| ExtraTrees, toutes fenêtres simples | .18166 | .18667 | .19672 |
| ExtraTrees, +29 natifs | .19399 | .20868 | .21426 |
| ExtraTrees, +29 F3 | .19111 | .20126 | .21154 |

Brier, plus faible = préférable. L'architecture multi-échelle simple aide ExtraTrees sur les trois horizons ; le modèle linéaire préfère le court seul à 32 et le long seul à 256. Comparaisons post-hoc (mêmes 90 groupes) : pour Logistic, perte courte moins perte longue −.01616 à h32, IC95 exploratoire [−.04323,+.01018], et +.04162 à h256, IC [.01047,.07106]. ExtraTrees −.00395 [−.01599,.00832] et +.02082 [.00854,.03335]. Le résultat court n'est pas statistiquement confirmé ; la tendance long terme se retrouve dans les deux modèles sur ce pilote. Ce ne sont pas des intervalles confirmatoires corrigés pour toutes les comparaisons.

**0/12 critères exploratoires de gain des champs au-delà de la base multi-échelle.** Les deux backends dégradent les probabilités pour les trois horizons dans les deux familles de modèles. Les contrastes supplémentaires dégradent également tous ces duels. L'ajout de C4 améliore seulement légèrement ET à horizon 256 dans les deux backends (+.00298 de réduction de Brier), aucun succès général. Les modèles à fenêtre seule n'accèdent qu'à une partie des 512 acquisitions ; il s'agit d'ablations d'information, non d'une comparaison d'efficacité d'acquisition à budget égal. Le comparateur complet utilise les trois fenêtres sur le même préfixe. La catégorisation fixe du régime spectral et les masques de disponibilité sont propres au pilote ; certains masques sont répétitifs. Les différences dérivées n'ajoutent aucune acquisition physique indépendante. Un effet du choix de représentation ou de régularisation ne démontre pas une information physique supplémentaire.

## Ce que nous ferions ensuite
1. Séparer réellement état local, tendance de fond, mémoire intermédiaire et propagation. Tester préfixes chronologiques disjoints, retards orientés et horizon futur sur nouvelles familles et nouvelles mesures réelles.
2. Conditionner chaque contraste sur l'échelle, cadence, support, bruit et nul approprié ; mesurer l'effet incrémental sur une base multi-échelle simple avant de parler d'intérêt propre à TLog.
3. Comparer modèles cumulant de l'information passée à coût d'observation égal, choix d'une mesure intermédiaire ou répétition, cas non identifiables et abstention. Ne pas confondre association dans les deux sens et causalité.
4. Préserver les quatre classes, les 29 champs, les ancres, distinguer d, n, référence 4, largeur de fenêtre et poids. Recalibrer les nuls au même support et corriger multiplicité globale sur tous les horizons. Valider indépendamment avant une nouvelle version universelle.

Le pilote montre une différenciation d'échelles, mais ne démontre ni une nouvelle classe physique, ni l'universalité de la référence 4, ni une nouvelle alerte fiable. Outil de référence V3.2.4 SHA-256 f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464.
