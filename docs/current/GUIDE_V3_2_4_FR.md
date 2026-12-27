# TLog V3.2.4 candidate S62 — contrat d'intégration

Candidate logicielle autonome, sans campagne embarquée ni remplacement de la théorie.
Les deux textes, le registre de 29 champs et les quatre classes restent inchangés.
Les voies F1/F2/F3 et les interfaces historiques de la V3.2.3 sont maintenues.
Ancienne V3.2.3 : 9ec18a92d349564de3065a18d0adb519c89044d1452d3119454abc12249e35f3.
Nouvelle candidate : f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464.

## Exécution

Python 3.10+, NumPy et SciPy. Aucun téléchargement automatique.

```sh
python TLog_V3_2_4_Universel_Candidate.py --verify
python TLog_V3_2_4_Universel_Candidate.py --selftest-unified
python TLog_V3_2_4_Universel_Candidate.py --selftest-all
python TLog_V3_2_4_Universel_Candidate.py --help-all
```

### S62-A : correction du support D2 de F3
Lorsque le nuage F3 dépasse 220 vecteurs, le pas de sous-échantillonnage (stride) rend
les indices retenus différents des slots d'origine. La fenêtre de Theiler exclut désormais
les paires dont la distance en **slots d'origine** est inférieure ou égale à W,
au lieu de mesurer leur distance sur la rangée comprimée.
Le calcul scalaire et son diagnostic utilisent la même fonction statique.
Cette correction modifie légitimement certaines valeurs de CorrelationD2 et les sorties F3
qui en dépendent. Elle ne rend pas les distances indépendantes. La pente de D2 à échelle finie
n'est pas un plateau de dimension validé. Les calibrations et résultats historiques restent
attachés à leur version ; une comparaison scientifique doit recalibrer à méthode identique.
Les 28 autres champs F3 sont inchangés dans le banc A.
Aucun changement de l'estimateur D2 natif, ni adoption d'un nouveau régime.

API descriptive : `s62_f3_d2_detail(cloud, theiler=2)`. 
Option `starts` : slots originaux entiers croissants ; option `phase` : phase du stride,
0 par défaut. Pour une durée physique, utiliser `theiler_time=..., dt=..., clock_provenance=...`,
sans fournir `theiler` simultanément. La durée est convertie en slots par arithmétique rationnelle.
Les compteurs dirigés/non-dirigés, exclusions, distances positives, petites ou nulles,
les refus et les rayons retenus sont exposés. Les slots explicitement déclarés ne sont
pas vérifiés par une horloge externe.

### S62-B : qualification métrologique opt-in
`S62QualifiedSeparation` est une API expérimentale descriptive, non un détecteur.
Les anciennes fonctions de scan et leurs nuls restent strictement ceux de S61.
L'API distingue la valeur zéro véritable, la variance sous-résolue, l'absence de support,
et les cas numériques non estimables.

```python
import numpy as np
from TLog_V3_2_4_Universel_Candidate import S62QualifiedSeparation, S61MomentTree

x = np.array([[0.0],[0.125],[0.25],[0.375]] * 4)
x[8:] += 0.25
instrument = S62QualifiedSeparation(x, S61MomentTree, resolution=0.0625)
result = instrument.global_score(np.array([8]))
print(result["value"], result["status"], result["eligible"])
# Pour des intervalles explicites [a,b), [c,d) :
result = instrument.score([0],[8],[8],[16],floor=0.05)
```

La résolution peut être scalaire ou spécifique à chaque flux, exprimée dans l'unité d'origine.
Elle n'est pas une confiance statistique et le plancher ne remplace pas la résolution.
La conversion puissance de deux est réversible sur les valeurs reçues, ou refusée.
Une variance subnormale est refusée conservativement. Les valeurs manquantes restent NaN
dans cette API NumPy (ne jamais convertir ce NaN en zéro). Uniquement les champs éligibles
peuvent être exploités comme ratio descriptif. L'API n'établit ni diagnostic de régime,
ni causalité, ni avantage de détection physique. Aucune nouvelle route CLI de régime.

## Reconstitution statique

Depuis la racine du corpus, avec le parent exact S61 et les fragments A/B R1 :
`python s62/root/build_candidate.py`.
Le constructeur vérifie leurs SHA-256, remplace exactement les deux définitions D2
à leur emplacement, ajoute une section 19 lisible et deux groupes d'autotests,
met à jour la version et le manifeste, puis recalcule les empreintes de sections
et le scellement canonique. Aucun exec, import dynamique, ni monkey-patching.
`audit_build.py` contrôle la reconstruction bit-à-bit, les symboles et les textes théoriques.
Les deux travaux scientifiques et leurs preuves restent séparés.
