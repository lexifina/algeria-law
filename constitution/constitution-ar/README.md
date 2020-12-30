# دستور الجمهورية الجزائرية الديمقراطية الشعبية — النص العربي

Arabic text of the Constitution of Algeria (2020 revision), one file per article: `preambule.md` and
`art-001.md` ... `art-225.md`, each starting `# المادة N`. The French text is in `../constitution/`.
Arabic is the official language of the State (Art. 3); the Journal officiel publishes the Constitution in Arabic
and French.

- Version: 2020 revision (Décret présidentiel n° 20-442 of 30 December 2020), in force 2020-12-30
- Text of 2020: published by the Constitutional Court, <https://cour-constitutionnelle.dz/ar/2023/05/06/%d8%a7%d9%84%d8%af%d8%b3%d8%aa%d9%88%d8%b1-3/>
  (retrieved 2026-12-10), checked word by word against the Journal officiel (Arabic edition) n° 82 of
  30 December 2020, <https://www.joradp.dz/FTP/jo-arabe/2020/A2020082.pdf> (its text layer and two OCR readings
  of the printed pages). Where the two differ (8 words, listed in FIXES in `tools/constitution/append.py`) the Journal officiel wording is used; Art. 184, absent
  from the Court's page, and the numbering of the items of Art. 223 are taken from the Journal officiel.
- Numerals are written with Western digits, as in the Journal officiel of 2020.
- sha256: A2020082.pdf `778ba537b311f50a57a7ebee5ee343df45e0d8af466b67eded2b9273dc56f3d6`;
  Court page as retrieved `7af90dea2e766f9710920e95086a287756f334ea36e0e4cc1d2e6593f6abe181`.
- Reproduce: `python tools/constitution/append.py constitution/constitution-ar --version 2020`.
