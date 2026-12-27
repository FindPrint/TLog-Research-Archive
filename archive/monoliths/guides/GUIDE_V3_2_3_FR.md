# TLog V3.2.3 — candidate logicielle S61
**SHA-256 :** 9ec18a92d349564de3065a18d0adb519c89044d1452d3119454abc12249e35f3. 758 817 octets et 20 409 lignes. Parent V3.2.2 exact 0f1f7248aca79b75fc073f31088e861f8ae20a8568a38c63a0ac3a16d40abb50. Le fichier actif est autonome en une source lisible (Python >=3.10, NumPy et SciPy), pas un programme sans dépendances. L'archive historique demeure indépendante. Les expériences sont distinctes.

## Contrôles
```sh
python -m pip install numpy scipy
python TLog_V3_2_3_Universel_Candidate.py --verify
python TLog_V3_2_3_Universel_Candidate.py --doctor
python TLog_V3_2_3_Universel_Candidate.py --selftest-unified
python TLog_V3_2_3_Universel_Candidate.py --selftest-all > tests.json
```
Les sorties machine sont des documents JSON; les traces d'autotest vont sur stderr. Les tests logiciels ne sont pas une validation physique.

## Séparation signée numérique
Le calcul de séparation historique utilisait la différence de sommes cumulées des carrés, vulnérable à l'annulation. Le nouveau moteur emploie des moments centraux fusionnables en float64, moyenne compensée et correction de fiabilité positive. Les méthodes observées et substituts utilisent le même moteur. Les conventions de pondération, de sélection et de plancher historique restent; les sentinelles zéro non estimables restent explicitement distinguées dans les nouveaux champs de statut. Cet ancien contrat d'agrégation est conservé, et ne doit pas être interprété comme une probabilité physique. À très faible amplitude, le seuil absolu historique est une limite documentée. Quand une résolution n'est pas déclarée par l'interface, elle n'est pas inventée. Une étendue non représentable est refusée. Les ex æquo peuvent changer de position secondaire lorsque l'ancien score différait uniquement par arrondi; pas de promesse de parité au bit près pour les scores volontairement corrigés.

## Route prospective optionnelle
```sh
python TLog_V3_2_3_Universel_Candidate.py --prospective --input donnees.json
```

Fichier JSON minimal (les données sont illustratives, trop courtes pour certaines batteries) :
```json
{"values": [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23], "cutoff": 20, "order": "ordered_time", "route": "battery", "backend": "native"}
```
`cutoff` est le nombre exclusif de slots depuis le début, non un timestamp; seules les valeurs du préfixe sélectionné sont converties numériquement. Le fichier JSON entier doit néanmoins être syntaxiquement valide. Sans cutoff, la route est explicitement rétrospective. La déclaration de l'ordre et de l'horloge n'est pas une vérification physique de causalité.

Les routes `F1`, `F2`, `F3`, `battery`, `growth` gardent les conventions de leur backend. Pour un signal ordonné, `theiler_samples` (nombre de slots bruts) ou `theiler_time` (durée dans l'unité de `dt`, avec provenance d'horloge déclarée) est optionnel pour `battery` et `growth`. Les quatre estimateurs variantes restent distincts de la batterie historique; aucun effet n'est réinjecté dans F1/F2/F3 ni dans les modèles nuls agrégés. L'option n'est pas universellement validée; F3 possède déjà sa petite exclusion historique. Le support interne qui n'est pas exporté reste explicitement non déclaré, pas renseigné artificiellement. La dette de comptage historique de D2 F3 relevée dans S61-V demeure hors de cette correction.

La théorie et les quatre classes sont préservées; les nouveaux contrats ne prouvent ni causalité ni nouveau régime.
