# S88-D — Relations transversales conjointes, audit du monolithe natif

## Résultat
V3.3.0 candidate inchangée. Huit critères préfixés sur huit réussis, sur 256 groupes IID synthétiques réservés (64 groupes de 256 par famille). Le test est méthodologique ; il ne constitue pas une preuve physique, clinique ou causale.

| Famille | Rejets exact4 à α=.05 | Gain médian conditionnel (bits) | IC95 % bootstrap par groupe |
|---|---:|---:|---:|
| Nul indépendant | 1/64 | -0,000391 | [-0,000699 ; -0,000085] |
| Relation d'ordre 3 | 3/64 | +0,000009 | [-0,000071 ; +0,000089] |
| Parité d'ordre 4 | 64/64 | +0,485422 | [+0,462323 ; +0,495353] |
| Inversion hors apprentissage | 64/64 | -1,776336 | [-1,789047 ; -1,757971] |

Le rejet de l'interaction ne garantit pas sa transportabilité, ni sa direction causale. Le taux ponctuel de faux rejets est faible dans les deux nuls testés ; son IC de Wilson va jusqu'à 12,90 % pour l'ordre 3, donc aucune borne universelle de FPR à 5 % n'est revendiquée.

## Comparaison native
- Témoin factoriel équilibré quatre rôles : axe A, contrôle C, flux F, cible Y. La parité Y=A xor C xor F laisse toutes les marges d'ordre inférieur inchangées. Les 12 paires orientées natives donnent 0 comme séparation de localisation et de dispersion. La route axe externe topk donne 0 et verdict NON sur ce témoin descriptif.
- La route s46_multiaxis avec contexte C et conditionneur F retrouve un score descriptif crossfit de 1. Avec deux flux, le contexte composite C×F1 (déclaré sans Y) plus F2 donne aussi 1 ; le score sans contexte ou contexte partiel est proche de zéro. Il ne s'agit pas d'une recherche automatique de ce contexte.
- Les routes joint4/exact4 ne peuvent distinguer une parité d'ordre 5 à partir de ses seules marges d'ordre 4. s8-discrete retrouve le cumulant descriptif d'ordre 5 ; cela ne qualifie pas un test inférentiel automatique à cinq variables.
- Les vingt paires ordonnées de cinq flux ont chacune 60 observations communes alors que l'intersection de tous est vide. C8 doit refuser une analyse conjointe sans support commun.
- La cible n'entre jamais dans la construction des prédicteurs de réserve. s19_contract distingue le cas déclaré admissible et les alignements/répétitions/manquants non documentés. C7 teste l'interaction relativement aux marges inférieures, non sa causalité.

## Intégration recommandée
Conserver les analyses par paire comme comparateurs et ajouter la lecture conjointe déclarée (axe, cible, contrôle, flux), avec traçabilité de l'encodage du contexte, support commun, contrôle global de la multiplicité et refus hors apprentissage. Pas de moyenne des ancres ni d'invention d'un temps à partir d'un classement transversal. La preuve d'une synergie synthétique ne justifie pas un changement de classes, d'estimateurs, ou de référence 4.

## Reproduction
Code et protocole gelés avant réserve, sauvegarde privée A/C/D s88-acd-preheld SHA-256 b112557ea74cf7b0810f93d296377055aff5f7bac55822f0d580a957f9084733. Le fichier run.py attend le monolithe V3.3.0 à ../../s86/shared/TLog_V3_3_0_Universel_Candidate.py depuis le dossier d'expérience. Préparer ce chemin, vérifier son SHA-256 dans PROTOCOL.md, puis exécuter `python run.py dev` et `python run.py held` avec OPENBLAS_NUM_THREADS=1 et OMP_NUM_THREADS=1. Ne pas réajuster la DEV avant de comparer la réserve publiée. Le témoin supplémentaire pair_route_audit.py a été gelé avant réserve séparément. Deux exécutions held indépendantes concordent octet pour octet (HELD.json et SUMMARY.json). Données entièrement synthétiques.
