# S84 — Distinguer la dynamique des effets de l'observation

**Statut : recherche exploratoire et tests de métrologie, pas validation physique universelle.**  
Date : 29 décembre 2026. Auteur du projet : FindPrint (TagPrint).  
Instrument de travail gelé : [V3.3.0 candidate](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s83-controlled-detrending-v33-evidence/TLog_V3_3_0_Universel_Candidate.py), SHA-256 `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`. V3.2.5 historique active et textes théoriques, dont H4 et H8 candidate, intacts.

Les protocoles, scripts et ajustements DEV/CAL des trois volets A–C ont été sauvegardés avant l'accès aux réserves. Les trois ZIP privés ont été relus et comparés octet par octet avant GO (29 décembre, 13:08 UTC). Les résultats négatifs, refus et limites sont conservés. Les seuils scientifiques n'ont pas été modifiés après les réserves.

## Résultats synthétiques

| Volet | Critères préfixés | Conclusion |
|---|---:|---|
| A — C1–C8, 29 champs et acquisitions simulées | 2/7 | Un gain opérationnel local, aucune amélioration Brier confirmée ni contribution spécifique H8. |
| B — C7/C8, nuls et support causal | 3/7 | Appariement du support et du nul utile, détrendage détériore les sauts de niveau; aucun détecteur adopté. |
| C — échelles physiques réelles NASA/UCI | 0/8 | Transfert non confirmé, référence 4 et calibration D non estimables. |
| D — portabilité et contrat V3.3 | 154/154 assertions CLI; 16/16 tests adversariaux du comparateur | Cause de l'écart S45 reproduite; aucune modification du moteur ou du contrôle strict. |

## A. Familles et relations non linéaires

96 groupes réservés, 64 nuls réservés, 12 paires alias, 690 modèles et 546 seuils gelés. Les 29 champs F3 sont conservés séparément; H4, H8 et 23 familles d'estimands effectives, trois échelles et neuf orientations sont comparées, avec plusieurs représentations à budget d'acquisition commun. Sur la fenêtre méso, Brier brut complet simple 0,274254, +29 0,277199; triplet brut/tendance/résidu +29 0,264749 et H8 0,270807. Aucun de ces gains Brier ne franchit les critères. 0/64 fausses alertes C7 (borne Wilson 0,05662) dans ce banc; le triplet +29 détecte 9/32 événements contre 2/32 avec brut simple, mais les fausses alertes passent de 1/64 à 4/64 (borne Wilson supérieure 0,14998). Le simple sur support commun est descriptivement meilleur (Brier 0,241839, 0 faux positif), et le triplet H8 augmente encore les fausses alertes (8/64). G7 n'est donc pas une supériorité générale ni une réduction des faux positifs. Les 128 cellules orientées représentent seulement 64 designs distincts : un produit commutatif ne prouve pas deux causalités. 10/12 partitions placebos égalent/dépassent la partition réelle. 12 paires alias de vérités différentes donnent les mêmes observations et décisions. Le franchissement de 4 n'est pas un mécanisme.

## B. Métrologie C7/C8

À pas régulier, pour bruit IID de variance σ², ancrer une affine aux n observations strictement passées donne un résidu d'extrapolation causale de variance σ²(n+1)(n+2)/(n(n−1)). En régime de fenêtres pleines de taille fixe, le lag-1 vaut −4/(n(n+1)). Amorçage 16 vs plein 64 : variance marginale théorique +19,83 % sans changement de source. Ce témoin ne s'étend pas automatiquement au bruit autocorrélé, aux axes irréguliers, ni au détrendage rétrospectif.
	
Sur 960 nuls indépendants, référence fenêtre pleine/test mixte 115 fausses alertes contre 43 lorsque famille, opérateur et support sont appariés (11,98 % → 4,48 %, IC95 % de réduction [5,94;9,17] points, Holm 1,59e−20). Un nul IID incorrect donne 277/960. Le seuil par strate échoue toutefois sur IID (borne supérieure 12,65 %), et le nul brut appliqué aux résidus ne fait pas plus de fausses alertes sur ce banc (35/960). Sur les vrais sauts de niveau, la détection après événement baisse de 370/384 à 279/384. Les témoins simples du banc B isolent l'opérateur; l'examen des 29 champs est distinct (A). Les 192 paires alias ont les mêmes décisions. Une qualification C7 doit appairer le support interne de chaque ajustement, et non uniquement les indices externes.

## C. Échelles indépendantes sur données réelles

T. Brooks, D. Pope et M. Marcolini (1989), Airfoil Self-Noise, [DOI 10.24432/C5VW2C](https://doi.org/10.24432/C5VW2C), UCI/NASA. 106 configurations et six longueurs, 61 DEV, 45 réservées dont 30 de deux longueurs inédites. Régression Ridge et ExtraTrees sur même information brute ou reparamétrée de manière inversible. 0/8 critères. Le gain ET sur réglages inédits n'est pas confirmé (MAE 2,80801→2,49659 dB, IC englobe zéro); Ridge se détériore. Sur 103 contrastes de longueur appariés (8 groupes réservés), erreurs descriptives zéro 5,62724; log 3,68983; linéaire 3,42644; puissance libre gelée 3,38863 dB. Ce n'est pas une comparaison de dimensions critiques : le rapport de longueurs, le nombre de bandes, l'épaisseur et l'exposant de réponse ne sont pas D. **Aucun couplage physique brut positif et aucune ancre D indépendante ne satisfont le contrat de calibration.** V3.3 refuse correctement les 6 148 valeurs de batteries directes (8–19 bandes), ainsi que 9 222 positions des vues brut/tendance/résidu. Pas de données brutes republiées; source et attribution explicites.

## D. Diagnostic de portabilité historique S45

Le [tag S83](https://github.com/FindPrint/TLog-Research-Archive/actions/runs/52522768007) échoue deux fois au contrôle EXACT historique, tandis que la PR et main réussissaient. Les deux diagnostics CI contiennent les mêmes helpers et ranks, donc l'échec n'est pas une oscillation aléatoire. Sur le même hôte AMD et mêmes dépendances, les quatre combinaisons de dispatch NumPy SIMD et OpenBLAS établissent leurs contributions : SkylakeX + AVX512 reproduit les trois fichiers historiques octet par octet; Haswell + AVX2 reproduit exactement le helpers et ranks des deux runners en échec. 686 écarts de nombres flottants, maximum 1,14e−13, rangs historiques exacts; le troisième fichier de l'échec CI n'a pas été exécuté, ce qui n'est pas une réussite. Tests séparés sur les quatre profils, et diagnostic numérique qui ne remplace pas le SHA historique. Pas de portabilité universelle ni de test Intel physique distinct. Aucun workflow historique affaibli. **Explication expérimentale établie pour ces traces; la reproduction exacte exige toujours un runtime qualifié et une comparaison d'empreintes.**

L'audit CLI de V3.3.0 (31 invocations, 154/154 assertions, deux rejeux identiques), complété par 16/16 cas adversariaux du comparateur, ne requiert pas de nouvelle version. Exemple C7/C8 : mêmes indices de résidu disponibles, mais différents indices de l'affine passée; le contrat expose déjà les deux. Ne pas transformer un masque identique en certification de nul.

## Décision

Aucune nouvelle loi sur D, 4 ou les classes, aucune adoption scientifique globale. Le monolithe unique autonome V3.3.0 candidate est préservé; utiliser les nouveaux modules opt-in avec axe, support d'ajustement et modèle nul déclarés, et conserver brut, tendance, résidu séparément. Pour calibrer D, rechercher une expérience avec vraie mesure indépendante de couplage et plusieurs ancres géométriques, plutôt que d'assimiler un exposant à une dimension. Le contrôle strict S45 et le diagnostic portable restent séparés.

[Archives, empreintes et recettes](ASSETS.md) · [Rapport A](A_relations/REPORT.md) · [Rapport B](B_c7c8/REPORT.md) · [Rapport C](C_physical/REPORT.md) · [Rapport D](D_portability/REPORT_S84_D_FR.md).
