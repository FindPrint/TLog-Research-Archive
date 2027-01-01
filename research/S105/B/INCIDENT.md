# Incident de synthèse R0 → R1, sans changement du protocole

Le calcul initial gelé a terminé les 32 mondes DEV, 60 CAL, 64 HELD et 16
NOVEL. Le script R0 a alors écrit les deux atlas et échoué lors de la
construction de la table secondaire de retournement de polarité : variable
locale `y` non définie dans `evaluate()`. Voir `run.log`.

Avant reprise, aucune métrique de résultat n'a été imprimée ni aucun
`results.json` écrit. Le fichier R0, son protocole, le sceau de gel
(`GEL.sha256`), le sceau des modèles et l'étalonnage pré-HELD restent inchangés.
Le diff `R1.patch` ajoute une seule ligne au script R1 : les étiquettes nominales
`(0,1)` répétées exactement pour les **64 mondes HELD**, dans le même ordre
que les prédictions de ce lot. Aucune donnée NOVEL ne participe à ce vecteur.

Le lanceur `finalize_r1.py` lit uniquement les mondes existants et refait les
ajustements DEV/CAL, puis exige une identité de SHA-256 globale et par modèle,
et l'égalité de l'étalonnage, avec les sceaux d'avant HELD. Il exige aussi que
les deux atlas reconstruits soient identiques à ceux produits par R0.
La reprise ne génère aucun monde supplémentaire, ne change ni les critères,
ni le modèle, ni les observations, ni le monolithe. Les résultats sont
rejoués ensuite avec le même lanceur et audités indépendamment.

Le fichier temporaire `models.pkl` a servi à vérifier le hash du modèle gelé ;
il n'est pas nécessaire pour refaire les modèles et n'est pas redistribué.
