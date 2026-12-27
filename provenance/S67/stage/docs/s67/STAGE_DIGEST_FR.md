# F25–S01 à S66 — registre des résultats et sources

Commit public : `efae97b02e8db79891c33d49a8e00188cff0c6e1`. Voir `SOURCE_INDEX.json` pour les 389 références résolues et empreintes calculées. Le lien d'une pièce ZIP ouvre le contenant public ; le chemin membre est indiqué exactement. Aucun calcul expérimental S01–S66 n'a été réexécuté dans cette synthèse et aucune nouveauté physique n'est revendiquée.

**Tiers de lecture** : historique documentaire (S01–S37, pas de rejeu complet de la sélection publique) ; rapport/audit de campagne (S38–S66, statut de rejeu tel que documenté et non vérifié à nouveau) ; voir nature analytique, technique, locale, transfert ou rétrospective séparément. Un test logiciel ne constitue jamais une validation physique. Les catégories `mixed`, `negative`, `counterexample`, `technical` ne comptent pas les succès comme échantillons statistiques.

## S01 — impulsions Ising quantique
**negative · local_held_reported.** Sur huit systèmes réservés, joint vs simple FPR 4/128 vs 1/128; détection amplitude forte 89/128 vs 83/128, IC groupés incluant zéro.
*Périmètre :* Impulsions Hamiltoniennes simulées, pas DQPT ou chaos; répétitions de shots non indépendantes du système; pas adoption.
Source : [Historique_F25_S01-S08_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S01-S08_audit.zip) · membre `S23_payloads/resultat_s1_quantique_README.md`.

## S02 — ruptures et structures physiques
**negative · local_held_reported.** Omnibus localise 11,938% vs 5,891% mais FPR maximal 43,44% vs34,69%; verdict ne pas adopter V2.6.
*Périmètre :* 12 824 trajectoires de différents splits, ne pas additionner aux bancs physiques; localisation offline.
Source : [Historique_F25_S01-S08_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S01-S08_audit.zip) · membre `S23_payloads/resultat_s2_root_report_base.md`.

## S03 — géométrie et classes
**mixed · local_held_reported.** 240 prédictions du domaine Ising classique, RMSE L80 .10311→.06802 et L112 .10907→.06898; consensus capteurs dépend des nuisances; C1+C3 ne transfère pas.
*Périmètre :* Gain géométrique local et non gain T_log; R1 résiduel non classe fondamentale; biais de mélange étudié plus tard.
Source : [Historique_F25_S01-S08_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S01-S08_audit.zip) · membre `S23_payloads/resultat_s3_root_report_s3.md`.

## S04 — axe R1
**negative · analytic_exact / local_held_reported.** R1 est affine dans le profil standardisé des 26 champs; RMSE .055625→.0554385, IC gain inclut zéro; meilleur comparateur géométrique .0490418.
*Périmètre :* Représentation dérivée, pas information indépendante ni C5/C6.
Source : [Historique_F25_S01-S08_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S01-S08_audit.zip) · membre `S23_payloads/resultat_s4_root_report_s4.md`.

## S05 — marginales et joint
**mixed · analytic_exact / local_held_reported.** Témoin de parité: mêmes marges simples et pairwise, troisième ordre différent; test relationnel ciblé prometteur mais porte FPR commune non franchie.
*Périmètre :* Complément par rapport au résumé marginal, pas nouvelle donnée physique ni causalité.
Source : [Historique_F25_S01-S08_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S01-S08_audit.zip) · membre `S23_payloads/resultat_s5_root_report_s5.md`.

## S06 — interactions et mélange MCMC
**mixed · local_held_reported / methodological_audit.** Ordres connectés 4–5 gagnent sur banc construit; le gain classique 22,57% n'est pas validé physiquement (audit échauffement), S6B à burn ×8 non confirmant.
*Périmètre :* Reprise des chaînes, pas rejet universel du modèle; gain connecté ne crée pas une classe.
Source : [Historique_F25_S01-S08_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S01-S08_audit.zip) · membre `S23_payloads/resultat_s6_root_report_s6.md`.

## S07 — support conjoint et données IID
**mixed · local_held_reported / analytic_exact.** MCAR20: intersections propres 452/3360 vs globales 85/3360; Wolff qualifié S7B RMSE .0236856→.0236942, sans gain; LB binaire aberrant ≈9,9991e11.
*Périmètre :* Tirs IID expérimentaux sans chronologie; intersections propres sous hypothèses de manques, non effet causal.
Source : [Historique_F25_S01-S08_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S01-S08_audit.zip) · membre `S23_payloads/resultat_s7_root_report_s7.md`.

## S08 — profil discret et complément
**negative · technical_reported / local_held_reported.** Profil discret de joint explicite sans dimension fictive; base relationnelle 10/120 erreurs vs ajout classes13/120, C4 indirect21/120, 0/2 portes.
*Périmètre :* L'alphabet discret ne doit pas être traité comme nuage continu; modèle de dépendance limité au joint mesuré.
Source : [Historique_F25_S01-S08_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S01-S08_audit.zip) · membre `S23_payloads/resultat_s8_root_REPORT_S8.md`.

## S09 — Hamiltonien latent / intervention
**mixed · analytic_exact / local_held_reported.** Loi visible identique pour deux mécanismes à β=1, risque 1/2 à priors égaux; seule nouvelle porte confirmatoire est observation complémentaire.
*Périmètre :* Hamiltoniens spécifiques fixes; modifier température ou observer variable cachée peut lever l'alias sous hypothèses. Pas phase universelle.
Source : [Historique_F25_S09-S16_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S09-S16_audit.zip) · membre `S23_payloads/resultat_s9_root_REPORT_S9.md`.

## S10 — choix de capteur et ablation
**mixed · local_held_reported.** Portfolio nominal 348/3840 erreurs vs686 lecture unique; hors modèle risque parmi retenus 14,17% ou38,38%; ajouts C1–C4 ne passent pas les portes.
*Périmètre :* Portfolios construits; coût des lectures et qualité calibrée distincts; pas avantage adaptatif universel.
Source : [Historique_F25_S09-S16_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S09-S16_audit.zip) · membre `S23_payloads/resultat_s10_root_REPORT_S10.md`.

## S11 — zéro sentinelle et variance nulle
**mixed · analytic_exact / local_held_reported.** Binaire n96: séparation bornée 2029/3200 vs d historique1059/3200, FPR3/1600 chacun; gain noyau exact/near, cas weak/medium/strong inchangés.
*Périmètre :* Deux groupes constants différents peuvent donner d historique=0, pas absence d'effet; crossfit puissance absolue faible.
Source : [Historique_F25_S09-S16_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S09-S16_audit.zip) · membre `S23_payloads/resultat_s11_root_REPORT_S11.md`.

## S12 — audit fondements
**technical · analytic_exact / technical_reported.** Deux textes théoriques embarqués distincts; V2.4 explicite haute dimensionnalité ≠ chaos; SHA externe historique non authentifié dans cette campagne.
*Périmètre :* Vérification de provenance/algèbre et garde, pas preuve physique; ne pas extrapoler aux autres branches PDAC/V8.
Source : [Historique_F25_S09-S16_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S09-S16_audit.zip) · membre `S23_payloads/resultat_s12_root_REPORT_S12.md`.

## S13 — fiabilité prospectivement simulée
**negative · local_held_reported.** Sur 640 réservés, toutes classes contre base: ΔBrier +.009867 IC[.002864,.017749]; 391/640 sans batterie disponible.
*Périmètre :* Vérité = erreur RMS instrument, pas phase/chaos; couverture et risque séparés, pas adoption.
Source : [Historique_F25_S09-S16_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S09-S16_audit.zip) · membre `S23_payloads/resultat_s13_root_REPORT_S13.md`.

## S14 — loupe quatre classes
**negative · local_held_reported.** Seuils historiques localisent SAT→DIV457 au lieu de256, CRIT→DIV472; témoin neutre sans rupture SOLIDE. 19 nuls: p min .05.
*Périmètre :* Panneaux exploratoires, diagnostic de seuil peu fiable; pas de chronologie causale.
Source : [Historique_F25_S09-S16_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S09-S16_audit.zip) · membre `S23_payloads/resultat_s14_root_REPORT_S14.md`.

## S15 — contradictions multiéchelles
**mixed · analytic_exact / local_held_reported.** Différences r_ij=-r_ji, cycles nuls sur support commun; carte descriptive des seuils/persistance, sans gain décisionnel confirmé.
*Périmètre :* Dérivés déterministes du registre n'ajoutent pas d'information conditionnelle; calibrations directionnelles hétérogènes ne sont pas toutes antisymétriques.
Source : [Historique_F25_S09-S16_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S09-S16_audit.zip) · membre `S23_payloads/resultat_s15_root_REPORT_S15.md`.

## S16 — interaction haute ordre et persistance
**mixed · analytic_exact / local_held_reported.** Parité k=3/4: toutes marges propres identiques, moment conjoint diffère .7; transport des durées descriptif, enrichissement inférieur à référence simple.
*Périmètre :* Interaction spécifique à loi observée; persistance non nécessaire ni suffisante à une rupture.
Source : [Historique_F25_S09-S16_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S09-S16_audit.zip) · membre `S23_payloads/resultat_s16_root_REPORT_S16.md`.

## S17 — hiérarchie d'information conjointe
**mixed · local_held_reported / analytic_exact.** Les contraintes de MaxEnt d'ordre croissant peuvent mesurer l'information perdue; 780/780 ajustements sur comptes exacts rejoués; C4 spectrale absente dans les six profils quantiques.
*Périmètre :* Méthodes préexistantes, qualité d'appariement et vrai effectif requis; données quantiques réutilisées, pas validation inter-lab.
Source : [Historique_F25_S17-S23_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S17-S23_audit.zip) · membre `S23_payloads/resultat_s17_root_REPORT_S17.md`.

## S18 — test exact ordre quatre
**mixed · analytic_exact / local_held_reported.** Fibre 2x2x2x2 des marges triples fixes; test exact retenu comme référence expérimentale dans domaine IID binaire; pas gain natif/ordre3–4 réel confirmé.
*Périmètre :* Hypothèses multinomiales et sélection, pas mécanisme latent; deux labels joints Sassari insuffisants.
Source : [Historique_F25_S17-S23_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S17-S23_audit.zip) · membre `S23_payloads/resultat_s18_root_REPORT_S18.md`.

## S19 — contrats d'observation
**mixed · technical_reported / local_held_reported.** Qualification contractuelle et axe temporel/externe/IID distincts; 7 sorties qualification+3 loupe rejouées exactes selon rapport.
*Périmètre :* Métadonnée déclarée ne prouve pas vraie indépendance; 64 unités simple plancher, non seuil de puissance.
Source : [Historique_F25_S17-S23_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S17-S23_audit.zip) · membre `S23_payloads/resultat_s19_root_REPORT_S19.md`.

## S20 — contradictions contre référence
**negative · local_held_reported.** Gain vs comparateur historique local mais modèle physique direct supérieur; classes/contradictions/T_log ne montrent pas d'avantage général.
*Périmètre :* Test de représentation, pas création d'information conditionnelle; perturbation instrumentale peut dépasser changement dynamique.
Source : [Historique_F25_S17-S23_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S17-S23_audit.zip) · membre `S23_payloads/resultat_s20_root_REPORT_S20.md`.

## S21 — résidus et Kalman
**mixed · analytic_exact / local_held_reported.** Ridge résiduel physique RMSE .102006→.086504 avec classes, mais direct .050437 meilleur, correction direct .058272 dégrade.
*Périmètre :* Sous loi nominale Kalman optimale; local gain contre référence faible n'est pas validation de nouvelles classes.
Source : [Historique_F25_S17-S23_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S17-S23_audit.zip) · membre `S23_payloads/resultat_s21_root_REPORT_S21.md`.

## S22 — transfert externe
**negative · transfer_reported.** RepoIMU 132 fenêtres/22 groupes, NLL physique .646773 vs combiné .781689; 0/2 critères; BROAD et topologie non confirmés.
*Périmètre :* Modèles gelés sans refit; référence et repères qualifiés; données humaines privées agrégats publics.
Source : [Historique_F25_S17-S23_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S17-S23_audit.zip) · membre `S23_payloads/resultat_s22_root_REPORT_S22.md`.

## S23 — apparition vs persistance
**negative · retrospective_reported.** RepoIMU qualifié 90 fenêtres/15 groupes: 54 fiables stables,9 apparitions,5 récupérations,22 persistances. NLL apparition .4557 physique vs .6235 combiné.
*Périmètre :* Diagnostic rétrospectif sur données connues; prédiction future peut refléter erreur déjà présente.
Source : [Historique_F25_S17-S23_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Historique_F25_S17-S23_audit.zip) · membre `S23_payloads/resultat_s23_root_REPORT_S23.md`.

## S24 — architecture statique
**technical · technical_reported.** Audit V2.5.1 retire blobs cachés et redéfinitions tardives; poids C2/C3 hétérogènes et plancher0.07 maintenus pour parité; SHA externe non authentifié.
*Périmètre :* Audit architectural uniquement, pas validation physique ou réévaluation des seuils.
Source : [Campagnes_S23-S28_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S23-S28_audit.zip) · membre `S37_archive/S24/README_AUDIT.md`.

## S25 — parité architecture et calibrations
**negative · technical_reported / local_held_reported.** Calibrations aggravent Brier vs historique +.006402 IC[.000583,.012055]; 0/2 portes; architecture V2.5.2 séparée.
*Périmètre :* Petit pilote B=5 et poids historiques hétérogènes; absence resolution ≠ résultat négatif qualifié.
Source : [Campagnes_S23-S28_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S23-S28_audit.zip) · membre `S37_archive/S25/root/README_S25.md`.

## S26 — support et C4
**negative · analytic_exact / local_held_reported.** Défaut de gain commun produit observation équivalente à changement latent; 112 trajectoires, 768 vues, qualification C4 sensible à bruit et longueur; V2.5.3 architecture seule.
*Périmètre :* C4 comme témoin qualifié, non détecteur automatique de chaos; aucune adoption.
Source : [Campagnes_S23-S28_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S23-S28_audit.zip) · membre `S37_archive/S26/root/README_S26.md`.

## S27 — support commun
**mixed · technical_reported / local_held_reported.** SampleEn préfixe400 identique 48/48 lorsqu'on prolonge 513→1025, rang d'IAAFT peut changer; les variantes principales échouent 0/2.
*Périmètre :* Nuls construits sur support différent sont non comparables; correction de cohérence n'est pas efficacité détecteur.
Source : [Campagnes_S23-S28_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S23-S28_audit.zip) · membre `S37_archive/S27/root/README_S27.md`.

## S28 — contrat observation et réplication
**negative · technical_reported / transfer_reported.** Qualification import/timestamps, V2.5.4; 0/3 comparaisons principales, contrat commun NLL dégrade +.059355 IC inclut0.
*Périmètre :* Réplication S27 ne transfère pas; qualification support ne justifie pas jeter des informations propres.
Source : [Campagnes_S23-S28_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S23-S28_audit.zip) · membre `S37_archive/S28/root/README_S28.md`.

## S29 — information commune/privée
**negative · analytic_exact / local_held_reported.** Support commun et information complémentaire séparés, fusion structurée commune/privée et fusion TIC non adoptées.
*Périmètre :* Accord de deux capteurs non indépendant peut masquer cause commune; conserver supports disjoints.
Source : [Campagnes_S29-S33_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S29-S33_audit.zip) · membre `S37_archive/S29/root/README_S29.md`.

## S30 — prochaine mesure
**negative · local_held_reported.** Sélection adaptative guidée par contradictions ne démontre pas supériorité au simple à coût égal.
*Périmètre :* Choix prospective et oracle rétrospectif séparés; mesure de qualité supposée peut être erronée.
Source : [Campagnes_S29-S33_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S29-S33_audit.zip) · membre `S37_archive/S30/root/README_S30.md`.

## S31 — transfert du choix de capteur
**negative · transfer_reported.** Sélecteur ancres S30 PULSE non confirmé sur15 nouvelles personnes ni C2+C4 sur4 familles neuves; calibration par étalon réduit risque mais couverture 41.55% dans mode inversé.
*Périmètre :* Garantie robuste seulement sous ensemble de modèles spécifié; pas universalité.
Source : [Campagnes_S29-S33_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S29-S33_audit.zip) · membre `S37_archive/S31/root/README_S31.md`.

## S32 — qualifier contradiction
**negative · local_held_reported.** Rouen simple 14.686 vs complet87.782 erreur d'estimation;6 paires indiscernables identiques; garde 17/96 acceptées sans erreur mais couverture insuffisante.
*Périmètre :* Hors-support et extrapolation; zéro erreur sur peu d'acceptés n'établit pas sécurité.
Source : [Campagnes_S29-S33_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S29-S33_audit.zip) · membre `S37_archive/S32/root/README_S32.md`.

## S33 — échelle et extrêmes
**negative · methodological_audit / local_held_reported.** Extrêmes créés par deux valeurs d'entraînement et orientations redondantes; complet robuste dégrade41.13% vs simple historique et14.75% vs simple robuste, 3/6 portes.
*Périmètre :* Pas de correction post hoc choisie comme modèle validé; capteur hors support peut être réel.
Source : [Campagnes_S29-S33_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S29-S33_audit.zip) · membre `S37_archive/S33/root/README_S33.md`.

## S34 — extrême informatif/artificiel
**negative · local_held_reported.** Overflow complet améliore le raw mais échoue face au simple overflow; garde globale refuse tout sur 36 cas réels; simple atteint minimum analytique 6 alias.
*Périmètre :* Transformations déterministes et disponibilité ne font pas découverte physique; résultat local.
Source : [Campagnes_S34-S37_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S34-S37_audit.zip) · membre `S37_archive/S34/root/README_S34.md`.

## S35 — mesure discriminante
**mixed · analytic_exact / local_held_reported.** Risque minimal à priors égaux (1−TV)/2. Acquisition enrichie ne satisfait pas critères; capteur non séparateur ne lève aucune ambiguïté.
*Périmètre :* Valeur de la mesure dépend de la cible et des hypothèses; vrai budget, pas sélection oracle.
Source : [Campagnes_S34-S37_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S34-S37_audit.zip) · membre `S37_archive/S35/root/README_S35.md`.

## S36 — hypothèses compatibles
**negative · analytic_exact / local_held_reported.** Sous double inversion, risque singleton nominal 9.75%→99.75%; paire P/I alias gardée avec deux hypothèses; seulement2/6 portes sur taille/risque.
*Périmètre :* Réduire ensemble peut exclure vérité; singleton absent est résultat scientifique.
Source : [Campagnes_S34-S37_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S34-S37_audit.zip) · membre `S37_archive/S36/root/README_S36.md`.

## S37 — contrats de mesure bornés
**mixed · analytic_exact / local_held_reported.** Nominal contrat borné couvre100% vs68.89% naïf; hors calibration gain couverture22.96% et offset5.93%; natif enrichi −52.4% MAE sur autre banc.
*Périmètre :* Garantie conditionnelle bornes/calibration; ne pas extrapoler hors enveloppe.
Source : [Campagnes_S34-S37_audit.zip](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/Campagnes_S34-S37_audit.zip) · membre `S37_archive/S37/root/README_S37.md`.

## S38 — atlas instrumentation
**mixed · analytic_exact / local_held_reported.** Polynôme six paramètres réduit à 3 coefficients, Jacobien rang3; 64 copies tromperaient trace4→130, covariance correcte4. Affine 104/104 invariants sur banc; cadence/durée changent.
*Périmètre :* Rang exact ne garantit pas séparation sous bruit; invariance peut masquer variation réelle.
Source : [TLog_Recherche_Notes_Cumulatives_S38.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/TLog_Recherche_Notes_Cumulatives_S38.md).

## S39 — normalisation segmentaire
**counterexample · analytic_exact / local_held_reported.** Rupture affine modifie91/104 champs sur64 points; standardisation séparée les efface 0/104, que rupture physique ou instrumentale.
*Périmètre :* Ne pas confondre traitement de forme et dynamique; conserver brut, paramètres, support.
Source : [TLog_Recherche_Notes_Cumulatives_S39_Public.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/TLog_Recherche_Notes_Cumulatives_S39_Public.md).

## S40 — Voie3 et fuite temporelle
**mixed · technical_reported / local_held_reported.** R2 corrige violations suffixe16/24 et18/24→0/24; stationnaires8/12→6/12 alertes; quadratique prédit mieux que géométrique sur Hénon.
*Périmètre :* Correction logicielle ne règle pas calibration, ancien HELD déjà connu; pas validation aveugle.
Source : [README_S40.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S40.md).

## S41 — calibration et nulls
**negative · local_held_reported / analytic_exact.** Avec4 cibles B60, p min Bonferroni8/61=13.11% rend rejet impossible à5%; chronologie98/240 utiles et51/400 faux; mêmes résultats deep ajouté.
*Périmètre :* Résolution Monte Carlo et échangeabilité différentes; absence d'évidence ≠ impossibilité ou non qualification.
Source : [README_S41.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S41.md).

## S42 — redondance et métrologie
**negative · analytic_exact / local_held_reported.** 12 contrastes4 ancres rang3;812 différences29 champs rang28 par construction scalaire. RF physique Brier .110727→.173604 enrichi,0/10 critères.
*Périmètre :* Registre réel contient catégorie, comparer seulement numériques homogènes; LB pathologie 9.999e11, pas nouvelle structure.
Source : [README_S42.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S42.md).

## S43 — spécificité C4 et seuil
**mixed · local_held_reported / methodological_audit.** 756 différences28 numériques rang≤27; C4 brute local Ridge réduit erreur réelle de2.17→1.55 mais ET gain2.7%, contrastes dégradent.
*Périmètre :* C4 piste, pas confirmation; m3→12 bruit blanc même système T_log bascule.
Source : [README_S43.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S43.md).

## S44 — géométrie réponses et gain local
**mixed · local_held_reported / transfer_reported.** 29 champs 7→1 erreurs /192 sur synthétique deux capteurs; pas gain en contrastes ni transfert Ising. C4 brute gain10.6%/5.3% sur11 personnes, IC inclut0.
*Périmètre :* Effets locaux sous modèle; aucune nouvelle phase ni règle causale.
Source : [README_S44.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S44.md).

## S45 — relations et C4 externe
**negative · local_held_reported / transfer_reported.** 0/4 C4 conditionnelle, 24/40 contrastes passent seuil local pourtant0/20 adoption; EMG/TaiChi non confirmation.
*Périmètre :* Artefact de nul périodique, aucun rejet stationnaire = preuve physique; humain agrégats.
Source : [README_S45.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S45.md).

## S46 — contextes et monolithe unifié
**mixed · analytic_exact / technical_reported / local_held_reported.** Contexte masqué 96/96 associations →4/96 déclaré; collider gain conditionnel +.60750 vs direct+.38011. Cible constante et ties gardés.
*Périmètre :* Même distributions confondeur/médiateur; conditions d'identification et nuls, pas causalité. Logiciel candidat uniquement.
Source : [README_S46.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S46.md).

## S47 — segmentation et C4
**mixed · local_held_reported / transfer_reported.** Rappel rapproché90.625% dans cas multivarié, variance/dépendance manquées; E2 indépendante F1 .1315 vs .1388 brut. C4 cadence gain local, pas confirmation globale.
*Périmètre :* Pas V3.1 de segmentation; protections LB V3.0.1 distinctes des études.
Source : [README_S47.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S47.md).

## S48 — contextes, C4 et ruptures
**mixed · local_held_reported / transfer_reported.** C4 0/8 portes; contextes14/14 sur1 040 groupes construits, rares non qualifiés. Segmentation partiellement utile sur niveau sans gain universel.
*Périmètre :* SHAP/masques/duplications ne sont pas nouvelles observations; SEMG gain Ridge local couverture insuffisante.
Source : [README_S48.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S48.md).

## S49 — nuls autocorrélés et support
**mixed · local_held_reported / analytic_exact.** AR bloc 6/160 faux vs IID142/160; AR .99 local bloc45/80 vs rotation2/80. HARTH 15 personnes, contrastes favorables exploratoires.
*Périmètre :* Permutation doit correspondre à structure; cause commune et collider démontrent non-causalité; HARTH réanalyse S50.
Source : [README_S49.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S49.md).

## S50 — C4 et redondance
**negative · reanalysis_reported / local_held_reported.** HARTH m4=0 sur343/354 à cause indicatrices catégorielles; 6 différences rang3, mêmes prédictions Ridge≈1e−14; contraste ne prouve pas information nouvelle.
*Périmètre :* 15 sujets déjà vus; regroupements placebo confondent spécificité; pas ré-optimisation HELD.
Source : [README_S50.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S50.md).

## S51 — métrologie et log
**negative · local_held_reported / methodological_audit.** Log(m) Brier .15950 vs marge .17024 mais linéaire .15262/racine .15347 mieux; aucune porte adoption. Métrologie InformationD1 support prototypée V3.1.
*Périmètre :* Dimension estimable sous conditions; tailles multiples nécessaires identifier loi log; gap quantique sectoriel invalidé, non preuve physique.
Source : [README_S51.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S51.md).

## S52 — métrologie et acquisition
**negative · local_held_reported / methodological_audit.** Métrologie 8960/10752 comparables; acquisition complément vs red gains2.50/2.75pp sous seuil3pp; Ising seulement9/252 critères.
*Périmètre :* Aucune adoption, erreur de gap h=0 corrigée par audit dense posthoc, données agrégées.
Source : [README_S52.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S52.md).

## S53 — transfert représentation
**negative · local_held_reported / methodological_audit.** F3 ET C123→C4 Brier .15442→.11086 mais pseudo-classes et validation suivante fragilisent spécificité; n seul change signe seulement via estimateur, 193/256 LB de budget.
*Périmètre :* Local gain non universel; AMD réel non qualifié à S53, portabilité abordée ensuite.
Source : [README_S53.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S53.md).

## S54 — falsification C4 et croissance
**mixed · local_held_reported / transfer_reported.** C4 local favorable S53 non confirmé:1/12 C4,1/8 contrastes; croissance locale WISDM piste à contrôler.
*Périmètre :* Aucune classe nouvelle; choix de graine non preuve de gain, AMD non qualifié à cette date.
Source : [README_S54.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S54.md).

## S55 — croissance locale et réplication
**mixed · transfer_reported / technical_reported.** HAPT LR .03887→.01831 avec MaxLyap F3, effet analogue croissance scalaire. Corpus HAPT déjà S19–S23 (erratum); MotionSense montre sensibilité d'horizon.
*Périmètre :* Reconstruction R1 et métadonnées séparées, pas exposant physique ni nouveau détecteur.
Source : [README_S55.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S55.md).

## S56 — croissance vs vérité dynamique
**negative · analytic_exact / local_held_reported / transfer_reported.** OU vrai contraction −2/s mais médianes pente locale +2.055,+1.939,+2.051/s. HAR70+0/8 critères. Crossover F3 LR .26685→.19067 local seulement.
*Périmètre :* Pas égalité pente locale/exposant vrai; statut support et cadence; accord de signe sélectionné tous vrais positifs non valide.
Source : [README_S56.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S56.md).

## S57 — qualification métrologique
**technical · technical_reported.** 134/134 autotests et 5220/5220 valeurs brutes parité; support Theiler, croissance, métadonnées, flux, horloge déclarée, pas causale.
*Périmètre :* La validation logicielle ne valide aucune interprétation de régime; voies homonymes estimands distincts.
Source : [README_S57.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S57.md).

## S58 — information observable
**negative · local_held_reported.** A0/4,B0/4,D0/8; C2/12 uniquement complément fixe. Contradictions et prédiction de risque sans gain; Ising négatif.
*Périmètre :* Bancs différents non poolables; nuages alias et comparateurs simples.
Source : [README_S58.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S58.md).

## S59 — fondement canonique4
**mixed · analytic_exact / local_held_reported.** Pour phi^p canonique D_c=2p/(p−2), quartique4; à D=4 flot marginal peut changer malgré T=0. D0=4.5,D1=3.91476,D2=3.63703 même objet; m6→3 IID172/180 signes.
*Périmètre :* Identité arbre sous hypothèses opérateur, D spatial et b=L/L0; dimensions géométriques non dynamiques. Ising log local vs L² mais puissance libre non battue.
Source : [README_S59.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S59.md).

## S60 — refactor et audits numériques
**mixed · technical_reported / local_held_reported.** Refactor 1.311MB→725797B, parité moderne; Cohen-d offset1e8 déplace split41→58, oracle41. Pente flot4D HELD −.4247 IC[−1.0129,.1642].
*Périmètre :* Correction à faire distincte; couplage fini non significatif, aucune validation du4 par score.
Source : [README_S60.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S60.md).

## S61 — séparation et prospective
**technical · technical_reported / local_held_reported.** 331776 cellules séparation stable oracle Decimal80, erreur norm max1.819e−13; API cutoff n'utilise pas futur; Theiler opt-in.
*Périmètre :* Séparation et garde ne certifient pas puissance; anciens seuils absolus et ex aequo documentés.
Source : [README_S61.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S61.md).

## S62 — Theiler et résolution
**technical · technical_reported / local_held_reported.** 158/158 autotests; F3 D2 indices d'origine, 160/480 cas corrigés dont10 inversions d−4 à observations mêmes. API unité/résolution sépare zéro véritables/refus.
*Périmètre :* Correction ciblée D2 F3 et statut, pas estimation physique; permutation AR/dérive inadéquate.
Source : [README_S62.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S62.md).

## S63 — pilote multihorizon
**negative · local_held_reported.** 180 groupes,90 HELD;0/12 gains +29 par rapport simple multihorizon, F3/natif dégradent Brier aux3 horizons dans2 modèles.
*Périmètre :* Pilote, choix fenêtre=information différente, pas duel physiquement égal de coût.
Source : [README_S63_PILOT.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S63_PILOT.md).

## S64 — tomographie directionnelle
**mixed · analytic_exact / local_held_reported / transfer_reported.** 120/120 directions nonlin carré/signe opposé mais cause cachée120/120 associations apparentes,6/8 gates; union faux9.2–10%; physique70/96 signes changent capteur seul.
*Périmètre :* 42 contrastes7 échelles rang6; relation prédictive non causalité; gaz et couverture insuffisante: 44/144 communes, 0/6.
Source : [README_S64.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S64.md).

## S65 — hydraulique et information capteur
**negative · analytic_exact / transfer_reported.** SKAB0/3 portes; persistance label non estimable (0 DEV faible fraction). Analytique h0 répétition .11765 vs compC .20690; h2 compC .14076 vs répétition .41173; biais inverse meilleur choix.
*Périmètre :* Un appareil, onset connu; changement d'objectif et covariance. Copie ne vaut pas acquisition indépendante; aucune causalité.
Source : [README_S65.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S65.md).

## S66 — invariances d/4/n/w et moyenne
**negative · analytic_exact / local_held_reported / retrospective_reported.** Protocole/DEV/modèles reconstruits exacts; 0/139 portes C stabilité/r4/log/T/C4; B affine0/3599 changements, m/tau r4 260/512 flips, 64 aliases50% erreurs. Moyenne bloc vs décimation effets opposés selon modèle.
*Périmètre :* Même dynamique/diff support, coût physique différent moyenne/décim; 4 n'est pas universel; gain géométrique TwoNN local pas toutes gates. Supplément après HELD, pas preuve fusion interclasse.
Source : [README_S66.md](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README_S66.md).

