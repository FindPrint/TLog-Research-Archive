# Reproduire l'inventaire public
Le contrôle est épinglé à la source S98 et aux commits historiques identifiés dans l'index. Il ne cherche ni ne publie de données privées. Les métadonnées Git publiques minimisées observées à la date de l'audit sont incluses. Pour comparer les baselines de conservation, télécharger le ZIP public épinglé S98 :
https://codeload.github.com/FindPrint/TLog-Research-Archive/zip/2a4a1f71f14a878ab5c4535acd11c104665ac53c

Puis, dans un dossier de travail séparé :

```sh
sha256sum -c PUBLIC_INDEX_SHA256.txt
python verify_preservation.py /chemin/S98.zip
python verify_early_manifests.py
python audit_public.py --metadata SANITIZED_REMOTE_META.json --codeload /chemin/S98.zip
```

Le dernier script re-télécharge les témoins publiés (environ 120 Mo au total), sans redistribution. Les API et URL peuvent changer; le résultat original avec date/audit et empreintes est préservé. Ne pas assimiler présence Git à la conservation intégrale d'originaux privés. Les 180 ZIP non réouverts ne sont pas certifiés octet à octet lors de cette session.
