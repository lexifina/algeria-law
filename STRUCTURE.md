# Structure of this repository

One folder per text, by kind, year and number, in the names of the Journal officiel; one file per article.

| Folder | What | Example |
| --- | --- | --- |
| `constitution/constitution/` | Constitution (2020, revised 2026) | `art-089.md` |
| `code/<code>/` | Codes: `code-civil`, `code-commerce`, `code-famille`, `code-penal`, `code-procedure-civile-administrative`, `code-procedure-penale`, `code-organisation-penitentiaire`, `code-route`, `code-justice-militaire` | `code/code-civil/art-124.md` |
| `loi/<année>/<numéro>/` | Lois | `loi/1990/90-11/` (relations de travail) |
| `loi-organique/<année>/<numéro>/` | Lois organiques | `loi-organique/2012/12-01/` |
| `ordonnance/<année>/<numéro>/` | Ordonnances | `ordonnance/2005/05-02/` |
| `decret-presidentiel/<année>/<numéro>/` | Décrets présidentiels (numbered) | `decret-presidentiel/2024/24-68/` |
| `decret-executif/<année>/<numéro>/` | Décrets exécutifs | `decret-executif/2010/10-98/` |
| `decret-legislatif/<année>/<numéro>/`, `decret/<année>/<numéro>/` | Décrets législatifs (1992-1994), other numbered décrets | |
| `reglement/<année>/<numéro>/` | Règlements (Banque d'Algérie and others) | |
| `arrete/<année>/<mois>/<jour>-<objet>/` | Arrêtés and arrêtés interministériels (no number: signature day and object) | `arrete/2011/12/26-fixant-les-caracteristiques-techniques-du/` |

In each folder: `README.md` (title, source, list of provisions), `visas.md` (the preamble: "Vu ..."), `art-NNN.md`
(`art-060-bis-1.md` for Art. 60 bis 1), `signatures.md`. A text without numbered articles is in `texte.md`.

The year is the year of the text's number (`24-68` is 2024); an arrêté's year and month are those of its signature.
No folder holds more than 1,000 entries. `data/paths.json` maps every act id to its folder.

Not taken: individual decisions (appointments, ends of office, name changes, naturalisations, decorations,
delegations of signature), corrigenda, announcements, and every issue before 2002 (scans without a text layer).
Case law (Conseil/Cour constitutionnelle) is in the private repository `algeria-law-caselaw`.
