# uganda — reconnaissance (MOD-16)

Dépôt GitHub PRIVÉ public-policy-guides/uganda (créé le 26/12/2026, Q93 b) ; notes chiffrées par git-crypt. Dossier ouvert le 26/12/2026 à la demande de l’auteur : chantiers par pays lancés depuis ce pane.
Premier chantier : MOD-16, repérer ce qui existe (modèles SOUTHMOD, travaux de l’IFS, études d’incidence). Notes dans docs/notes/.
Socle : ~/projets/public-policy-guides/core (conventions, agents). Rendre compte à la session roadmap par intercom.

## Guide (amorcé le 26/12/2026, décision 5 de l'auteur)

Édition anglaise, sans modèle OpenFisca ni déploiement : manifeste `structure-en.yml`, volumes `vat` (TVA),
`income-tax` (PAYE et Local Service Tax), `pension-contributions` (NSSF, PSPF) et `senior-citizens-grant` sous
`site/en/`, rédigés depuis `dispositifs/`. Rendu local, à ouvrir en `file://` (liens `./vat/index.html`, sortie locale
seulement) :
`uv run ppg-structure --manifest structure-en.yml --root site` (après tout changement du manifeste ou du socle), puis
`systemd-run --user --scope -q -p MemoryMax=14G -p MemorySwapMax=0 uv run ppg-assemble --manifest structure-en.yml --root site --output local_site --file-links`.
Autre voie, sans `--file-links` : `uv run ppg-serve local_site`.
