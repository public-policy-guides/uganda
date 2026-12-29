# Consignes pour les agents — repères socio-fiscaux : Uganda

Dépôt de rédaction du recueil « repères » (Ouganda) sur core (`ppg-core`, `../core`), édition principale en
anglais. Dépôts voisins : `ghana`, `ethiopia`.

**Règles générales** : `~/.pi/agent/AGENTS.md` (suivi des tâches, questions à l'auteur, délégation, mémoire, `~/data`,
mode autonome) et les conventions de core, `../core/docs/conventions/` : `core-et-surcharges.md` (agents, scripts),
`rendre-compte.md`, `sources-citations-datation.md`, `sources-tierces.md`, `chiffrement.md`, `structure-volume.md`, `arborescence-multi-book.md` (manifeste `structure-en.yml`),
`verification.md`, `politique-ia.md` (Q308 a : trailer « Assisted-by: <modèle> » sur tout commit fait avec un agent,
sous-agents compris ; phrase type dans `site/en/about.qmd`). Ce fichier ne garde que ce qui est propre à l'Ouganda.

## Particularités du dépôt

- **Dépôt privé ; trois régimes de fichiers** (convention `chiffrement.md`) : en clair, `site/`, `dispositifs/`,
  `glossaire.yml` et les `references.json` ; chiffrés par git-crypt, `docs/notes/` (backlog compris),
  `sources/registre.yml` et `sources/tiers/**` ; locaux et ignorés, les liens (PDF) de `sources/tiers/` et `.claude/`.
- **Sources** : provenance (URL, date, octets, SHA256) dans `sources/tiers/provenance.yml`. Dépôt de sources du pays (GUI-33, 27/12) : `~/data/policy-guides-sources/uganda` (privé,
  benjello/policy-guides-sources-uganda). Les documents y sont rangés dans `corpus/<organisme>/` (provenance.csv) ;
  `sources/tiers/` du guide n'en garde que des liens symboliques et `provenance.yml`. Tout nouveau document va au corpus,
  avec sa ligne de provenance, puis son lien et son entrée dans `sources/tiers/provenance.yml`.
- **Rapports de modèles tiers** (UGAMOD/SOUTHMOD, CEQ) : pistes seulement, jamais cités (`citable: false`) ; les
  recoupements sont dans `docs/notes/comparaison-sources-secondaires.md`.
- **Veille des données** (catalogues, accès, lignée des enquêtes UNHS et UNPS) : dans le dépôt privé roadmap,
  `docs/notes/donnees/uganda/` (décision Q134 a), pas ici.
- **Textes officiels** : la Gazette est payante sur le portail UPPC (compte de l'auteur ; aucun achat sans sa
  décision) ; ULII est souvent bloqué aux outils. Copies gratuites d'abord (Parlement, ministères, URA, Wayback).
- **Contrôles** : `uv run pytest -q tests` et
  `uv run ppg-verify-all --repo . --manifest structure-en.yml --root site --no-render`.
- **Backlog** : `docs/notes/backlog.md`, tenu à chaque point d'arrêt.
