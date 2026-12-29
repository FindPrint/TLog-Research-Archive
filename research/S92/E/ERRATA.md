# Erratum S92-E R0 → R1 — fixture mutable, pas moteur

Le premier rejeu a échoué au contrôle préfixé de nul externe
`external_axis_mismatch`. Une liste Python de timestamps `ts` était
réutilisée par les flux observés et les références externes dans le
constructeur synthétique. `deepcopy` préserve les alias internes à un
objet. Modifier la coordonnée du nul avait donc aussi modifié la
coordonnée de l'observation et des autres réalisations. Le témoin
annoncé comme désaligné n'était pas désaligné.

Diagnostic R0: modèle externe à masque différent refusé, rôle manquant
refusé, modèle externe à axe prétendument différent admis parce que
les deux axes étaient exactement identiques. Correction R1 : chaque
flux synthétique reçoit sa propre copie des listes timestamp/value dès
la construction. Aucun changement du contrat, des assertions gelées,
de la logique d'analyse ou du monolithe. Le R0, le premier échec et
les empreintes de protocole restent conservés. Aucun résultat scientifique
n'est impliqué.

## R1 → R2 — qualification des déclarations, revue indépendante légère

Deux risques de confusion ont été identifiés lors de la revue de code
sans calcul : le parser multiflux historique attribue un groupe
`default` si celui-ci est absent et un nombre JSON flottant peut
avoir déjà perdu sa précision source avant toute conversion rationnelle.
R2 refuse dans le **prototype externe** les groupes absents/vides et
les coordonnées de grille/timestamps consommés qui ne sont pas des
entiers ou chaînes décimales exactes. Les nombres flottants restent
permis comme valeurs de mesure. Aucun temps précis n'est reconstruit
à partir d'un flottant arrondi. Une réalisation externe dont la
déclaration est ambiguë refuse la famille entière. Cette correction
ne touche ni la source V3.4.0, ni les fixtures valides, ni le calcul
des 29 champs. `PRE_DECLARATIONS.sha256` fixe les tests supplémentaires
et le code/résultat R1 avant la modification. Le rejeu complet R2
comparera les sorties R1/R2 à l'octet.
