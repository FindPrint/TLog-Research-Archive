# S131-A — La référence 4 face aux échelles réservées et aux bandes finies

**Résultat** : la prédiction issue d'une référence mesurée conditionnelle réussit sur des a et β inédits lorsque les hypothèses de S130 sont satisfaites. Mais pour un transport à deux bandes ou une coupure finie, le signe asymptotique ne décrit plus nécessairement les échelles effectivement mesurées. Le modèle physique avec bandes mesurées indépendamment est alors beaucoup plus précis. Une bonne prédiction de la réponse instrumentale ne prouve pas une bonne prédiction de la physique.

## Déduction et nouveau modèle

Les expériences de S130 portaient sur les moments shell, ici on observe le **moment cumulé** q=1 :

M(T)=∫₁₆ᵀ t P(t)dt,  P(t)=∫ₖₘᵢₙ¹ k^(D−1)w(k)exp(−tλ(k))dk.

Pour λ=c k^a, w=k^β, kmin=0, D+β>0, P(t)~Γ((D+β)/a)/(a(ct)^((D+β)/a)). Alors, sous les hypothèses d'intégrabilité appropriées, M(T) croît en puissance si s>0, comme ln T si s=0, ou converge si s<0, avec s=2−(D+β)/a. La référence s'annule en R=2a−β. L'extension TLog=(D−R)ln b est égale à −a s ln b. Le seuil est celui d'un moment de retour, non un régime dynamique universel ni une preuve de la dimension critique supérieure d'Ising.

Sur une bande coupe-bas kmin>0, λ(k) est minorée par un nombre strictement positif : le moment converge **pour toute dimension D**. Dans le modèle BROKEN, deux lois de transport et de poids sont collées continûment à kc=1/4; leur superposition modifie les courbes finies, mais seule la bande infrarouge commande la puissance asymptotique. Il faut mesurer indépendamment les deux bandes si les échelles observées ne sont pas déjà dans le régime bas. Cela distingue référence critique asymptotique et estimation pratique.

## Protocole

432 groupes indépendants de simulation (54 DEV, 3×54 HELD mécanismes, 4×54 stress), 22 464 lectures scalaires. DEV a=1,25/2/2,75 et β=0/.4, HELD a=1,5/2,5/3 et β=−.25/.8 : a et poids jamais vus à développement; vérité D=2a−β+offset (offset autour du seuil, pas valeur de D fournie à la prédiction). Graines disjointes. Toutes données synthétiques, aucune donnée individuelle, aucune modification de V3.6.5.

- Mesure G de masse géométrique, K de dispersion, W d'excitation : six valeurs d'échelle × deux lectures indépendantes chacune, 36 lectures. Erreurs log indépendantes et bornées ±.015; amplitudes nuisibles non communes. Contrat de pente affine compatible avec les erreurs déclarées, et contrat à deux bandes si la structure est déclarée. G est mesurée sur le support physique au moyen d'un instrument séparé même quand la réponse est coupée. La déclaration du support et le kmin sont ici des vérités instrumentales idéales, pas la sortie d'un classifieur.
- Q : réponse aux huit tailles T=32,64,128,256,512,1024,2048,4096, doubles mesures indépendantes. Les quatre premières tailles sont disponibles pour ajuster une amplitude nuisible et les formes libres; les quatre dernières sont réservées intégralement aux scores. Chaque méthode reçoit les mêmes G/K/W, les huit lectures Q précoces et autant de lectures de validation. Le budget de 44 lectures pour l'ajustement par groupe n'est pas un coût physique complet.
- Comparateurs LOG, R4 fixe, conditionnel R=2a−β, puissance intégrée FREE/POWER/SAT_POWER, saturation exponentielle, et FORWARD qui intègre la loi de dispersion/excitation et la bande mesurées indépendamment. L'amplitude commune par modèle est ajustée sur Q précoce seulement. Les modèles asymptotiques utilisent F_s(x)=(x^s−1)/s, F_0=ln x, avec x=T/16. La courbe directe garde la borne supérieure finie et toutes bandes. Les modèles libres peuvent choisir une pente par groupe, sans disposer des mesures réservées.
- Les intervalles de pente reposent sur toutes paires compatibles et la projection de l'estimation affine dans le support déclaré. Ils sont des bornes déterministes conditionnelles, pas des probabilités de vérité. La continuité à kc est contrôlée au moyen d'enveloppes conservatrices; pas une démonstration nécessaire et suffisante de la continuité des deux ajustements indépendants. Le statut ne certifie pas l'exactitude physique du contrat d'acquisition.
- Dans FINITE, le s de l'intégrale idéale est conservé comme valeur contrefactuelle pour diagnostic, mais aucun signe de seuil asymptotique n'est certifié. En MISSING_SUPPORT, refus avant lecture de G/K/W : absence de résultat qualifié, non un défaut démontré des instruments.

## Résultats aux quatre échelles réservées

MAE de log M face aux mesures Q tardives (moyenne des deux lectures indépendantes à chaque échelle; jamais moyenne d'ancres hétérogènes).

| Forme | PURE (54) | FINITE (54) | BROKEN (54) |
|---|---:|---:|---:|
| LOG | .19518 | .21346 | .29288 |
| R4 fixe | .84490 | .81646 | 1.01304 |
| R conditionnelle | **.00604** | .19283 | .20229 |
| FREE | .00858 | .16539 | .19042 |
| POWER | .10712 | .28089 | .21677 |
| SAT_POWER | .12927 | .11516 | .29128 |
| SAT_EXP | .53826 | .35891 | .53652 |
| FORWARD bandes/support | .00604 | **.00583** | **.00839** |

PURE, gains conditionnel vs LOG .18914, vs R4 .83886, vs FREE .002538 ; IC bootstrap groupés 98,333% (Bonferroni 3 contrastes) respectivement [.13977,.24075], [.60163,1.09736], [.000773,.004444]. La petite amélioration vs FREE ne doit pas être assimilée aux gains plus importants: le bruit borné et la vraie famille sont ici favorables. Un groupe synthétique reste l'unité indépendante des IC; les huit points de réponse ne sont pas huit essais indépendants.

PURE et BROKEN : 108/108 dimensions D, exposants a, poids β et pentes s vrais couverts. 72 signes certifiés sans erreur, 36 abstentions au seuil. FINITE et MISSING_SUPPORT : 108/108 refus de certificat asymptotique. G1 et G2 positives. G3 positive descriptivement : dans FINITE, FORWARD réduit l'erreur vs FREE de ~96,5 % et vs meilleur comparateur SAT_POWER de ~94,9 %; dans BROKEN de ~95,6 % vs FREE. **Le seuil asymptotique ne suffit pas à prédire la courbe finie.** La qualification de la coupure ou des deux bandes explique où le modèle s'améliore. Le modèle FORWARD est correctement spécifié par construction; ce n'est pas un résultat empirique physique indépendant. G4 descriptif seulement.

## Stress et limites

- Coupure cachée : 36 signes nominalement certifiés, **18 fausses qualifications de croissance divergente** (la vraie intégrale converge), R conditionnelle MAE .19201, malgré 54/54 pentes/intervalle s couverts vis-à-vis du modèle contrefactuel. Bon étalonnage local de D/a/β ne suffit pas à garantir une observation infrarouge adéquate.
- Changement de bande caché : incohérence linéaire des K/W détectée 54/54 grâce aux six échelles, aucune conclusion de seuil. Cela ne prouve pas qu'un autre mécanisme caché sera toujours détecté.
- Gain de réponse caché, multiplicatif en T^0.25 : le modèle FREE a une MAE de .05659 face au signal reçu, conditionnel .69331. **Mais contre la réponse physique latente**, FREE dégrade à 1.00561, conditionnel .26018 (amplitude déjà contaminée par la réponse précoce). Donc un gain de prévision du signal instrumental peut masquer une forte erreur physique. Le vrai seuil n'est pas modifié, 36 signes conditionnels justes par G/K/W mais la prédiction de mesure échoue. La calibration et la cible doivent être indépendantes.
- Support inconnu : 54 refus explicitement nommés, sans prétendre que les comparateurs de forme libre fournissent une preuve de mécanisme. Toutes conclusions de cohérence après Q tardive sont rétrospectives; aucun seuil de résidu n'a été ajusté à la réserve.

Cette expérience ne démontre ni universalité de R=4, ni pertinence d'un poids libre ajusté par domaine. Elle montre pourquoi la valeur 4 se présente pour a=2,β=0,q=1, et comment tester une famille conditionnelle sans utiliser les valeurs tardives pour ajuster D ou R. Une future étude réelle doit qualifier une mesure indépendante de dispersion, d'excitation et de géométrie ainsi que son intervalle d'échelles observable; ce banc n'évalue pas les 29 estimateurs.

## Audit et reproducibilité

16 620 assertions indépendantes : 1 152 intégrales comparées en inversant l'ordre d'intégration (temps intégré exactement, quadrature adaptative en log rayon), erreur maximale log 1,56×10⁻¹⁵; 360 programmes linéaires pour bornes; reconstruction des graines, erreurs, coûts et scores; 144 tests adversariaux (remplacer toutes lectures tardives par 10⁹ laisse la totalité de l'ajustement identique). Les quatre sorties evidence/results/summary/audit sont rejouées byte-exactes. Aucun paramètre du protocole ni source gelée modifié après génération.

    python run.py --output evidence_rejeu.json
    python analyze.py --evidence evidence_rejeu.json --output results_rejeu.json
    python summarize.py --results results_rejeu.json --output summary_rejeu.csv
    python audit.py --evidence evidence_rejeu.json --results results_rejeu.json --output audit_rejeu.json

Les JSON contiennent uniquement observations synthétiques. CSV synthèse agrégée, manifestes et scripts autonomes. Aucune publication dans ce volet.
