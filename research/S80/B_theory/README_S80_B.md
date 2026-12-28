# S80-B · Fondements logarithmiques et prédiction indépendante des changements d'échelle

**Statut :** campagne synthétique clôturée, aucune adoption (0/4 critères préenregistrés). Annexe théorique exploratoire séparée, sans modification de la théorie d'origine, H8 ou du monolithe V3.2.5. Tous les groupes et données ont été générés ; aucune observation humaine ou expérience physique réelle.

## Résultats mathématiques (distincts de la prédiction)

L'annexe démontre sous hypothèse de continuité que l'additivité par changement d'échelle multiplicatif impose \(F(a)=K\ln(a)\). Le coefficient \(d-r\) n'est justifié comme contraste relatif que lorsque deux observables strictement positives sur un même support possèdent les pentes logarithmiques correspondantes. Plus généralement, intégrer la différence de pentes locales sur l'axe logarithmique impose une orientation, et des contributions opposées peuvent s'annuler. Une tension négative signifie parfois une croissance positive mais moins rapide que la référence ; elle ne permet pas de certifier le confinement. La référence commune 4 demeure une hypothèse, et n doit être distingué du nombre brut, retenu ou indépendant d'observations. Le témoin mathématique, incluant le contrôle de la fonction existante `scale_tension`, compte **2 668 assertions réussies** (écart flottant maximum 1,07 × 10⁻¹³). Ces identités ne valident pas une prédiction universelle.

## Protocole, qualification et indépendance

Avant DEV, les familles, bases, budgets, cibles, graines et critères ont été explicitement enregistrés. Après DEV, les 96 groupes générés et les 3 456 ajustements (six modèles × six hyperparamètres × 96 groupes) ont été archivés, avec la sélection complète. Le checkpoint comprenant ces résultats a été sauvegardé à distance puis relu à l'identique avant l'ouverture HELD. Les empreintes du code, du protocole et des données/ajustements DEV sont scellées dans FROZEN.sha256 et PRE_DEV.sha256.

Les six niveaux d'apprentissage par groupe comportent chacun deux mesures positives de niveau et deux mesures de pente locales avec bruits indépendants (24 scalaires mesurés). Tous les modèles reçoivent exactement les mêmes données. Aucun modèle accède aux niveaux cibles ; les quatre contrastes de validation résultent de six nouvelles échelles mesurées avec des erreurs indépendantes. On évalue les erreurs quadratiques moyennes des quatre contrastes par groupe avant inférence, pour ne pas traiter quatre intervalles corrélés comme quatre unités indépendantes. Les 192 groupes HELD sont nouveaux, dont 96 issus de trois familles entièrement absentes du DEV. Les six modèles utilisent les hyperparamètres fixés sur DEV ; le meilleur comparateur de capacité identique choisi en DEV est POWER. Le modèle candidat est l'intégrale d'une pente polynomiale quadratique en ln(L/L0) (quatre paramètres incluant l'interception), pas l'intégrale exacte de la dérivée analytique cachée.

Le générateur est volontairement contrôlé : certaines familles sont précisément représentables par l'une des bases. Les autres testent le transfert ; ni leurs choix ni leurs paramètres n'établissent une loi physique. Les exposants de référence r=2,4,6 sont imposés indépendamment. Les vraies réponses sans erreur de mesure constituent un critère secondaire, non un signal fourni au modèle.

## Résultats HELD

| Méthode | MSE mesurée global | Interpolation | Extrapolation | MSE vraie secondaire | MSE familles inédites |
|---|---:|---:|---:|---:|---:|
| CONSTANT | 0.032971 | 0.026436 | 0.039505 | 0.027872 | 0.044183 |
| LENGTH_POLY | 0.695847 | 0.021264 | 1.370430 | 0.685929 | 1.277160 |
| LOG_INTEGRAL | 0.103572 | 0.014352 | 0.192792 | 0.097597 | 0.194722 |
| POWER | 0.074559 | 0.013072 | 0.136045 | 0.068490 | 0.137266 |
| SATURATING | 0.118877 | 0.011559 | 0.226195 | 0.112484 | 0.225471 |
| SPLINE | 0.085829 | 0.014821 | 0.156837 | 0.079534 | 0.159155 |

| Famille (32 groupes) | CONSTANT | LOG_INTEGRAL | POWER |
|---|---:|---:|---:|
| log_flow | 0.047300 | 0.014141 | 0.018795 |
| length_power | 0.011636 | 0.012871 | 0.008347 |
| saturating | 0.006339 | 0.010254 | 0.008413 |
| log_periodic | 0.101007 | 0.544009 | 0.383375 |
| smooth_crossover | 0.016102 | 0.018309 | 0.011166 |
| two_crossover | 0.015441 | 0.021848 | 0.017256 |

### Critères préenregistrés, sans retouche
| Porte | Gain (comparateur−candidat) | IC95 % bootstrap apparié | p Holm | Verdict |
|---|---:|---:|---:|---|
| G1 | -0.070601 | [-0.107620 ; -0.037637] | 1.000000 | Échec |
| G2 | -0.029013 | [-0.044346 ; -0.015899] | 1.000000 | Échec |
| G3 | -0.057456 | [-0.087144 ; -0.031632] | 1.000000 | Échec |
| G4 | Couverture 100 % | Pire pénalité de famille +0,160633 (plafond +0,01) | — | Échec |

La prédiction issue de l'intégrale paramétrique réduit localement les erreurs sur les lois log_flow (0,014141 contre 0,018795 pour POWER) mais ne se généralise pas aux familles inédites. Le cas log_periodic est particulièrement difficile : 0,544009 contre 0,383375 POWER et 0,101007 CONSTANT. L'erreur d'extrapolation domine, et la dégradation persiste en comparant les vérités sans bruit. Contrairement à une prescription globale, la forme la plus parcimonieuse CONSTANT gagne au total sur les six modèles. **Aucune adoption** du modèle intégré testé. Il ne s'agit pas d'une réfutation d'une identité de calcul intégral ; elle réfute ici la préférence prédictive pour cette paramétrisation à données finies. Ce banc n'identifie pas un seuil universel 4, et ne confond pas la mesure relative avec un état physique. Une amélioration future serait la qualification prospective du support et des extrapolations, notamment en présence de profils périodiques ou d'inversions d'échelle, sans utiliser les résultats HELD pour refaire passer les portes du présent banc.

## Rejeu et provenance

Le banc est autonome (NumPy/SciPy) ; seul le contrôle mathématique du moteur exige la copie publique épinglée de V3.2.5. L'audit indépendant réimplémente les bases, contrôle la stationnarité des ajustements, recalcule les prédictions, les pertes par groupe et la qualification. **33 457** contrôles DEV réussis puis **54 076** contrôles de l'ensemble réussis, incluant les **4 608** prédictions scalaires HELD ; écart numérique maximal de l'audit 2,13 × 10⁻¹⁴, résidu de stationnarité maximum 5,93 × 10⁻¹³. Deux fichiers DEV et trois fichiers HELD ont été régénérés à l'octet près (REPLAY.json). Des différences de dernière décimale entre environnements sont possibles. L'inférence bootstrap et la randomisation par signes supposent les unités de groupe indépendantes et pour ce dernier test une symétrie des différences ; leurs résultats conservent les échecs, pas une preuve universelle. Le manifeste vérifie les octets, non la validité physique.

Lire ANNEXE_THEORIQUE_S80_B.md et REPRODUCTION.md pour les démonstrations, les précautions et les instructions de reproduction.
