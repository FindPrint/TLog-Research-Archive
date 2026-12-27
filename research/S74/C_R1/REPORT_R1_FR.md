# S74-C-R1 — Correction logicielle et réserve indépendante

## Verdict
Le défaut de déploiement de R0 est confirmé. Sa correction, **sans réajuster les coefficients ni les seuils**, a été auditée puis évaluée sur une nouvelle réserve indépendante. Deux contrastes d'acquisition complémentaire satisfont les critères fixés, mais les deux permettant d'attribuer un bénéfice spécifique au regroupement H7 ne les satisfont pas. La nouvelle mesure physique idéalisée explique le bénéfice soutenu par ce banc. Les classes théoriques, le monolithe et le texte original restent inchangés.

## 1. Défaut R0 conservé, pas de réécriture historique
Dans R0, le fit ordonne les 11 statistiques simples S0…S10 selon leur insertion numérique. L'écriture JSON avec tri des clés change cet ordre à la relecture : S0,S1,S10,S2,…,S9. Le déploiement applique ainsi les coefficients à des colonnes permutées, affectant le bloc partagé des 94 modèles. Poids et dimensions égaux ne suffisent pas à détecter ce défaut. L'audit indépendant a reproduit les prédictions R0 du modèle simple selon l'ordre lexicographique, et observé jusqu'à 1,0 de différence absolue avec l'ordre réel d'ajustement. Les scores R0 (2/4 portes dans le programme défectueux) sont conservés mais **invalides comme validation scientifique du modèle prévu**, même si le rejeu logiciel à l'octet près réussit.

L'archive R0 reste intacte SHA-256 826d9a43eb5deb1d427c7186b61353531a5c381b0b859ad8a980c18ef37862a0. R1 impose seulement l'ordre numérique des clés S, sans toucher aux listes de groupes/colonnes, masques, catégories, poids, clipping, degrés de liberté ou coefficients. Copie du fit original byte-identique SHA cacc53a283b656b0db41396e251879a006d549e5dade3d6d31dadd88ae03d092. Aucune nouvelle optimisation ni apprentissage. Le monolithe V3.2.5 original est toujours vérifié par SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc.

L'audit DEV refabrique en mémoire le prétraitement original et compare exactement les trois états de prétraitement sérialisés et les 94 designs/predictions des coefficients gelés avec la relecture R1. Tous concordent exactement. Les 94 ordres de colonnes sont explicites dans FEATURE_ORDER.json. Le remplacement de l'ordre ne modifie aucune grandeur.

## 2. Diagnostic POST-HOC sur la réserve R0 déjà exposée
Le rejeu corrigé des mêmes 64 groupes R0, POSTHOC_RESULTS.json, donne H7core=.244922, H7extra=.234613, H7red=.255563, UniformExtra=.238077 et S_extra=.260842. Trois contrastes sur quatre passeraient numériquement (H7core, H7red et S_extra), contre deux du programme défectueux. **Ce diagnostic de correction logicielle n'est pas une confirmation prospective**, car les observations ont déjà été exposées. Aucun choix ultérieur du fit, des caractéristiques, seuils ou critères n'a été fait à partir de ce résultat. L'estimation scientifique suivante repose uniquement sur la nouvelle réserve.

## 3. Protocole gelé et nouvelle réserve
Le gel R1 inclut le fit original, les 94 schémas de colonnes, le correctif, le protocole et la trace diagnostique. Checkpoint SHA 26e62772496a0e41a7a9cebd17cbc1dfb5036ec5a0bcf75c31bb66ff26b026e8 sauvegardé hors espace de calcul et relu à l'identique par le parent **avant** GO et toute génération nouvelle. Namespace 7403991 (nouvelle), même mécanisme HELD phase=1 de R0, 64 groupes factoriels 2^6, nouvelles graines, même bruit, budgets, vérités et quatre critères. Il s'agit de nouveaux groupes du **même générateur**, pas de nouvelles machines ni d'une classe physique indépendante. Les 64 observations principales diffèrent de leurs homologues R0; aucune donnée HELD neuve dans le fit.

Le score primaire est Brier moyen par groupe sur six cibles; 64 groupes, pas 384 unités indépendantes. Comparaisons H7extra contre H7core, H7red, UniformExtra et S_extra, même bootstrap groupe original, même test des signes/Holm, même gain minimum 0,01 et IC inférieur >0. C7 reste qualification transversale, aucune septième étiquette. Les 6 propriétés construites ne sont pas six états physiques strictement ordonnés; le module de mouvement, transfert tanh, changement imposé, relaxation AR, nombre de composantes et carte expansive ne sont pas une preuve de l'interprétation physique universelle de la théorie.

### Brier sur la nouvelle réserve
| Variante | Brier |
|---|---:|
| Simple | 0,273472 |
| RAW29 | 0,238492 |
| H4 = H5 = H7core | 0,239635 |
| Simple + extra | 0,243653 |
| Simple + red | 0,272065 |
| UniformExtra | 0,232979 |
| UniformRed | 0,239806 |
| H7extra | 0,228652 |
| H7red | 0,245175 |
| Chaîne forcée | 0,291667 |

| H7extra versus | Gain | IC95 groupes | Holm | Porte |
|---|---:|---|---:|---|
| H7core | +0,010983 | [0,007599 ; 0,014600] | 0,000340324 | PASS |
| H7red | +0,016523 | [0,012030 ; 0,021008] | 0,00000000111 | PASS |
| UniformExtra | +0,004327 | [0,001790 ; 0,006890] | 0,0327658 | FAIL marge |
| Simple + extra | +0,015002 | [0,001551 ; 0,029917] | 0,266154 | FAIL Holm |

Le comparateur H7core ne bénéficie pas des nouvelles voies d'acquisition; H7red contrôle deux voies redondantes à même budget. Leur différence avec H7extra confirme localement l'intérêt de capteurs complémentaires construits pour mesurer des modules autrement mélangés. Ce n'est pas un résultat de supériorité intrinsèque des sept noms. UniformExtra garde exactement les 33 champs et change la pondération; l'avantage spécifique du regroupement H7 ne franchit pas la marge. Simple+Extra ne passe pas Holm, et le résultat n'est pas robuste à ce comparateur plus direct.

### Six axes de vérité, scores descriptifs
| Cible | H7core | H7extra | Simple+Extra |
|---|---:|---:|---:|
| Confinement (module) | .2519 | .2508 | .2737 |
| Saturation (transfert) | .1926 | .1875 | .1803 |
| Transition imposée | .2720 | .2691 | .2841 |
| Ralentissement (pôle) | .1423 | .0848 | **.0375** |
| Complexité (composantes) | .2337 | .2293 | .2042 |
| Chaos (carte) | .3454 | .3504 | .4821 |

Le modèle simple + extra détermine le ralentissement avec 1 erreur/64, H7extra avec 2/64, H7core avec 9/64. Cette faiblesse locale de l'enrichissement est conservée. Les différences des autres axes ne sont pas des tests confirmatoires indépendants. Le chaos construit n'est pas une garantie sur l'exposant physique observé; la hausse du Brier H7extra sur cet axe contredit notamment une amélioration uniforme.

Les 16 pseudo-partitions contrôlent les mêmes 33 champs et tailles de blocs : 1/16 égale ou améliore H7extra. Ce résultat descriptif, faible résolution, n'établit pas une partition unique privilégiée. Toutes les additions/retraits et variantes restent archivées. H4, H5 et H7core sont strictement identiques à champs/poids égaux. Le contre-exemple combinatoire de chaîne forcée ne dépend pas des erreurs de déploiement : 64 tuples, sept codes d'effectifs 1,1,2,4,8,16,32; reconstruction exacte oracle au plus 7/64, erreur Hamming minimale 129/384, Brier oracle .16796875. Ce n'est pas une impossibilité de toute chaîne dynamique dans un domaine, seulement celle de cette compression déterministe dans cette grille.

C7 : 64 batteries principales +8 témoins (72; 2 088 objets de champ), 4/4 lacunes/constantes refusées et 4/4 quantifiés/clean disponibles descriptivement. Aucun taux de fausses alertes universel ni septième classe matérielle démontré.

## 4. Audit et reproduction
Le script indépendant audit_R1.py ne charge ni moteur ni modèle exécutable, ne refit rien. Il reconstitue les matrices de 94 modèles depuis les champs archivés, coefficients JSON, poids et ordres explicites, vérifie 36 096 prévisions, toutes exactes (écart numérique maximal 0), 853 assertions. Les gates sont recomputées à partir des départs latents, prédictions et groupe, avec même seed bootstrap. Rejeu frais intégral à trois workers (initial deux) : RAW et RESULTS identiques octet pour octet; deux rejeux mêmes graines ne sont pas deux réserves indépendantes. Les JSON de scores, scénarios, corrections et réserves sont explicitement séparés. 
**Conclusion :** la correction technique est démontrée; aucune modification du monolithe, aucune adoption d'une nouvelle classification physique. Deux gains d'acquisition dans ce banc factoriel sont reproduits dans une réserve fraîche correctement déployée. Les limites de la partition et des observables demeurent.
