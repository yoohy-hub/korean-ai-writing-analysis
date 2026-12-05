# Korean AI collaborative writing analysis

[한국어 안내](README.ko.md) · [Data dictionary](DATA_DICTIONARY.ko.md) · [Data availability](DATA_AVAILABILITY.md)

**Huan-Yi Liu** · Institute of Humanities, Sungkyunkwan University · [ORCID 0009-0000-9116-9810](https://orcid.org/0009-0000-9116-9810)

Version **1.1.0** provides the Python code, pseudonymized numerical and categorical data, and pseudonymized analysis-input text copies underlying the published article. The text file contains 84 task rows with the corresponding A, B and C texts (252 texts). Direct identifiers, identity keys, original identifiers, original source files and private coding rationales are not distributed. Release-scope review: **2026-12-05**.

**Reproducing Table 3.** The default run reproduces the original adjustment using the nine-test family. The six-test recalculation appears in a separate column. See [data and code availability](DATA_AVAILABILITY.md).

This package is the 2026-12-05 update to Zenodo Version 1.0.0. `korean-ai-writing-analysis-v1.0.0-update-20261205.zip`.

## Associated publication

This repository provides the Python analysis code and pseudonymized analytical data underlying the following published article. Cite the article when referring to the study's findings, and additionally cite the archived release when using the distributed code or data.

**English reference**

> Liu, H. (2026). Patterns of output and textual resource integration in AI collaborative writing among learners of Korean: Correspondences among learner drafts, parallel AI-generated texts, and final texts. *Journal of Korean Language Education, 37*(4), 541–574. https://doi.org/10.18209/iakle.2026.37.4.541

**Korean reference**

> 유환일. (2026). AI 협업 글쓰기 과정에 나타난 학습자의 산출 및 글쓰기 자원 통합 양상 -학습자 초고·AI 병렬 생성본·최종본의 대응 관계-. *한국어교육, 37*(4), 541–574. https://doi.org/10.18209/iakle.2026.37.4.541

The article DOI identifies the published study; the archived release DOI identifies the distributed code and analytical data.

## Study design and measures

Twenty-eight intermediate learners of Korean completed three writing tasks (self-introduction, secondhand sale and social media [SNS] post) in the first semester of the 2026 academic year. Each task yielded a learner draft (A), an AI-generated version (B) and a collaboratively revised final version (C), giving 84 tasks and 252 texts in total. Draft A was produced before Version B. The AI tools, the prompts and whether A was provided to the AI were not controlled separately; B is therefore not assumed to be independent of A.

The paper reports six automated measures across F1–F3:

| Category | Measures | Count |
| --- | --- | ---: |
| F1 Output fluency | Character, eojeol and sentence counts | 3 |
| F2 Lexical diversity | MATTR20 | 1 |
| F3 Syntactic complexity | Mean sentence length and predicates per sentence | 2 |
| Total | | 6 |

F4 is the number of manually coded grammatical errors per 100 eojeol. F5–F8 measure form–source correspondence. F9 assigns a single representative information-adjustment code to each meaning unit, whereas F10 permits multiple expression-adjustment codes. A proposition in C is classified as A/B-common when it occurs in both A and B. Integration refers to the combination of content elements from both versions, including propositions and the relations between them; it is not limited to information unique to either version. All coding values are retained as originally assigned.

## Repository contents and usage

| Path | Contents |
| --- | --- |
| `data/texts_pseudonymized.csv` | 84 task rows containing the A/B/C analysis-input text copies and previously assigned manual error counts |
| `data/resampling_order.json` | Fixed order of the 28 released participant pseudonyms and the BCa resampling settings |
| `data/text_metrics.csv` | 252 rows: pseudonymous keys, the six measures reported in the paper, previously coded F4 error rates and counts, and the short-text flag |
| `data/source_metrics.csv` | 84 rows of F5–F8 form–source measures and counts |
| `data/meaning_codes.csv` | 802 coded units with pseudonymous keys and F9/F10 labels (no text or free-text notes) |
| `paper_metrics.py`, `reproduce.py` | Preprocessing and remeasurement of the distributed pseudonymized analysis-input texts within the paper's scope |
| `rq1_reproduce.py`, `rq2_reproduce.py`, `public_statistics.py` | Reproduction of the statistical analyses from the distributed numerical and categorical data |
| `reference/aggregates/` | Archived reference results for the published measures |
| `tests/`, `validation/` | Validation checks and reports for the current release scope |
| `SHA256SUMS.json`, `파일검증.py` | Checksums for verifying the integrity of the distributed files |

Run the following commands with Python 3.12 from the package root directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B 파일검증.py
python -B 검증실행.py --output new_run/synthetic-tests.json
python -B public_statistics.py --output new_run/statistics
```

In Windows PowerShell, activate the virtual environment with `.venv\Scripts\Activate.ps1`. Each output directory must not already exist. The statistical reproduction produces 13 tables and `validation_report.json`; it neither reruns the NLP pipeline nor reclassifies the manual coding.

## Remeasurement from the distributed texts

The file `data/texts_pseudonymized.csv` contains `participant_id`, `task_id`, `genre`, `A_text`, `B_text` and `C_text`, together with the previously assigned `A_manual_error_count`, `B_manual_error_count` and `C_manual_error_count`. Run the measurement script first. It exports `text_metrics.csv` and `source_metrics.csv` into a new directory without modifying its input.

Before statistical replay from that new directory, copy the fixed researcher-confirmed coding file and the resampling-order file into it. This small copying step supplies the categorical annotations and bootstrap order; it does not recode the texts.

```bash
python -B reproduce.py --input data/texts_pseudonymized.csv --output new_run/metrics
python -c "from pathlib import Path; from shutil import copy2; [copy2(Path('data') / name, Path('new_run/metrics') / name) for name in ('meaning_codes.csv', 'resampling_order.json', 'table3_holm_family.json')]"
python -B public_statistics.py --data new_run/metrics --output new_run/from_texts
```

The first command measures the six F1–F3 indicators and the F5–F8 form-source indicators and component counts from the shared texts. F4 error rates use the previously assigned manual error counts. The final command replays the statistical analyses from the newly measured data and the unchanged coding labels. Each output directory must be new.

## Text provenance and pseudonymization

The distributed texts are copies of the actual analysis inputs with identified personal names and contact identifiers replaced. They are not images of the handwritten submissions or a claim of verbatim transcription. One A text retains a transcription/output preamble that was present in the analysis input; it was not silently removed during release preparation.

All 252 texts were reviewed for names and contact identifiers. The release replaces 31 identified spans: 21 personal-name spans, nine contact-account spans and one telephone-number span. Contact placeholders retain the original format and number of alphanumeric characters; every digit of the telephone number is replaced by zero (`0000-0000-0000`). Institutional names, fields of study, place names and personal histories are retained. This is pseudonymization with a defined scope, and indirect identification may remain possible from the retained contextual details. Identity keys and private replacement logs are excluded from the release.

The source-to-measurement comparison checks 1,512 values for the six automated indicators and 840 F5–F8 indicator/component-count values; no differences were found after the recorded substitutions. Manual error counts and researcher-confirmed F9/F10 coding values were not changed. The exact validation scope and results are recorded in `validation/text_deidentification_validation.json`. Remeasuring a published input does not independently reassess manual grammatical errors or meaning codes.

The text file is released for reproducibility. Do not add unprocessed source spreadsheets, identity mappings, private contact values, free-text coding rationales or analysis conversations to the public package.

To run the complete verification from the distributed writing data in one command, use:

```bash
python -B verify_text_reproduction.py --output new_run/full_reproduction
```

The command compares the regenerated measurements and statistical tables with the distributed references. The verification report compares the recomputed Holm p-values with the published thresholds and archived results.

## Computational scope and limitations

Measures are first computed for each text. For each learner and version, the values from the three tasks are then averaged with equal weights, yielding repeated measures for the 28 learners. Texts are not concatenated for remeasurement. Error rates are averaged across texts rather than computed from pooled error counts and pooled eojeol totals. Task-level comparisons are based on each learner's change from A to C (C − A).

Table 3 was calculated with a Holm family of nine omnibus tests. Note 5 describes the adjustment for F1–F3, which comprise the six measures reported in the article. The default Table 3 output reproduces the published adjustment for those six measures from newly calculated unadjusted p-values and the archived family size and ranks. The three unreported measures, their measurements and their p-values are withheld. The archived ranks apply to this study data. The undistributed tests are outside the scope of independent recalculation.

The `p_holm_original_9` column reproduces the values underlying the published table. The `p_holm_f1_f3` column shows the result of adjusting the six reported measures together. For sentence count these values are `p = .0016714150` (published threshold `p < .01`) and `p = .0005571383`, respectively. F4 uses its separate Friedman omnibus test. The three pairwise comparisons within each measure are Holm-adjusted as described in note 5. The genre comparison uses the six reported measures for its omnibus adjustment.

F1–F3 are analyzed with repeated-measures ANOVA, following the documented decision rule based on Mauchly's test and the Greenhouse–Geisser correction. F4 is analyzed with the Friedman test and pairwise Wilcoxon tests. MATTR20 is computed with a moving window of 20 morphemes. For texts with 1–19 retained morphemes, the whole-text type–token ratio (TTR) is used instead, and texts with no retained morphemes are coded as missing. This short-text rule applies to one text. Manual grammatical-error labels are not assigned by the Kiwi morphological analyzer.

F5, F6 and F7 use different denominators (A-exclusive types, B-exclusive types and all C types, respectively); they are therefore not proportions that sum to 100%. F8 is defined as (RB − RA)/(RB + RA), following the documented conventions for zero and missing values. Morphological bigrams are sets of unique surface-form/POS types extracted after punctuation removal and may span sentence boundaries.

The RQ2 BCa intervals use 20,000 bootstrap resamples, seed 20260820 and the fixed order of released participant pseudonyms in `data/resampling_order.json`. This order reproduces the original finite-resampling sequence rather than relying on alphabetical sorting of the public IDs. Confidence limits are checked against the unchanged original aggregate reference tables with relative tolerance `1e-8` and absolute tolerance `1e-9`. Computational agreement does not establish the validity of the manual coding, intercoder reliability or a causal educational effect.

## License and citation

The executable code is released under the [MIT License](LICENSE). The pseudonymized numerical data and coding labels, tables, validation records and documentation are released under [CC BY 4.0](LICENSE-DATA.md). Original learner materials that are not distributed are not covered by this release. See [LICENSE-DATA.md](LICENSE-DATA.md) for the terms for the writing texts and [CITATION.cff](CITATION.cff) for citation information.

> Liu, H.-Y. (2026). *Korean AI collaborative writing analysis: Code and pseudonymized analytical data* (Version 1.0.0, 2026-12-05 update) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24191921

**Earlier archived release — Version 1.0.0 only:**

> Liu, H.-Y. (2026). *Korean AI collaborative writing analysis: Code and pseudonymized analytical data* (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24191921

In-text citation: **Liu (2026)** or **(Liu, 2026)**. When referring to the study's findings, cite the related journal article separately.
