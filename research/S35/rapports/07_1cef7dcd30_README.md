# Vérification du parent et du monolithe universel
Parent S34 restauré intégralement depuis sa version livrée. Le script check_parent.py revalide CRC et SHA-256 de toutes les 6 037 entrées manifestées et du monolithe ; il recense séparément les manifestes historiques pouvant pointer vers des chemins non embarqués. La racine de l'archive est le référentiel de traçabilité.
 
Le monolithe V2.5.4 est inchangé, copie binaire de S34. Les sorties verify.json et doctor.json proviennent du CLI d'origine, sans installation automatique de dépendance. Les tests logiciels historiques sont exécutés à nouveau, pas les campagnes scientifiques S01–S34 en intégralité. Les preuves historiques restent préservées sans réécriture.
