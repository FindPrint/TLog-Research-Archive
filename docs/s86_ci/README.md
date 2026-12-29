# S86 : intégration de la révision CI S85

Aucune expérience ou donnée S86 n'a été modifiée. Cette branche hérite mot pour mot des contrôles de qualification S45 de S85, tout en conservant les résultats, manifests et anciennes versions.

- [Contrat CI exact à deux profils](../s85_ci/README.md), tests et résultats des deux qualifications.
- [Workflow actif](../../.github/workflows/reproduce.yml).
- [Workflow antérieur de la branche S86](../../provenance/S86-branch/layout/.github/workflows/reproduce.yml) et [manifeste antérieur de S86](../../provenance/S86-branch/layout/MANIFEST_PUBLICATION.sha256).
- [Manifeste de la révision S85](../../provenance/S85-ci/layout/MANIFEST_PUBLICATION.sha256).

Les profils AVX512 historique et Haswell/AVX2 distinct ne sont jamais assimilés. Aucune tolérance ni suppression des sorties historiques. L'outil V3.3.0 et les textes de théorie restent inchangés. La fusion S86 est conditionnée à la fusion vérifiée de S85, puis à la réussite de tous les contrôles propres à la PR S86.
