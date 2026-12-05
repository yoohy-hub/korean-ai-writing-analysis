# Data and code availability / 자료·코드 공개 범위

## English

Version 1.0.0, 2026-12-05 update provides the six automated F1–F3 measures, previously assigned F4 grammatical-error counts and rates, F5–F8 form-source measurements, and researcher-confirmed F9/F10 coding labels. Existing numerical measurements, manual labels and original aggregate reference tables are retained unchanged.

The release contains an 84-row `data/texts_pseudonymized.csv` with A/B/C text columns (252 analysis-input texts), 252 text-measurement rows, 84 task-level source-measurement rows, 802 meaning-unit coding rows, and `data/resampling_order.json`. The text copies and numerical tables share the released participant and task pseudonyms. Unit IDs in the coding table remain pseudonymous keys; the package does not provide source-alignment passages or individual coding rationales for the meaning units.

All 252 analysis-input texts were reviewed for personal names and contact identifiers. Identified names and contact identifiers were replaced in 31 spans (21 personal-name, nine contact-account and one telephone-number spans). Telephone replacement preserves the original number format and digit count, with every digit replaced by zero (`0000-0000-0000`). Institutions, fields of study, place names and biographical details are retained. These are pseudonymized texts with residual indirect-identification risk, rather than completely anonymous texts. Identity keys, original participant/task identifiers, direct-identifier metadata columns, source paths, original Excel/JSONL files, private replacement logs, free-text coding rationales and analysis conversations are excluded.

The text file contains the actual analysis-input copies after the stated substitutions. One A text retains a transcription/output preamble that was present in the analyzed input. The release does not claim facsimile or verbatim reconstruction of handwritten submissions. Comparison of the original and pseudonymized inputs found no differences across 1,512 six-indicator values and 840 F5–F8 indicator/component-count values. The existing manual error counts and confirmed meaning-code labels were not reassessed.

`reproduce.py --input data/texts_pseudonymized.csv --output new_run/metrics` recomputes the numerical measures. Copy `meaning_codes.csv`, `resampling_order.json` and `table3_holm_family.json` from `data/` into `new_run/metrics/`, then run `public_statistics.py --data new_run/metrics --output new_run/from_texts`. The README gives complete commands. BCa intervals use 20,000 resamples, seed 20260820 and the fixed released participant order, with original confidence limits checked at relative tolerance `1e-8` and absolute tolerance `1e-9`.

Table 3 was calculated with a Holm family of nine omnibus tests. Note 5 describes the adjustment for F1–F3, which comprise the six measures reported in the article. The default Table 3 output reproduces the published adjustment for those six measures from newly calculated unadjusted p-values and the archived family size and ranks. The three unreported measures, their measurements and their p-values are withheld. The archived ranks apply to this study data. The undistributed tests are outside the scope of independent recalculation.

The `p_holm_original_9` column reproduces the values underlying the published table. The `p_holm_f1_f3` column shows the result of adjusting the six reported measures together. For sentence count these values are `p = .0016714150` (published threshold `p < .01`) and `p = .0005571383`, respectively. F4 uses its separate Friedman omnibus test. The three pairwise comparisons within each measure are Holm-adjusted as described in note 5. The genre comparison uses the six reported measures for its omnibus adjustment.

Code is MIT licensed. Pseudonymized numerical data and coding labels, aggregate tables, validation records and documentation are CC BY 4.0. Undistributed original materials are not covered by these licences. Cite the related journal article for findings and the corresponding release for code or data use. The 1.0.0 record retains DOI https://doi.org/10.5281/zenodo.24191921. The 2026-12-05 update is distributed as `korean-ai-writing-analysis-v1.0.0-update-20261205.zip`.

## 한국어

버전 1.0.0의 2026-12-05 갱신본은 F1–F3 자동 지표 6개, 기존에 부여한 F4 문법 오류 수·오류율, F5–F8 형태 출처 지표, 연구자가 확정한 F9·F10 코딩값을 제공한다. 기존 수치, 수동 판정값 및 원 참조 집계표는 변경하지 않았다.

공개 파일에는 A·B·C 열을 담은 `data/texts_pseudonymized.csv` 84행(분석 입력 텍스트 252편), 텍스트 지표 252행, 과제별 출처 지표 84행, 의미 단위 코딩 802행 및 `data/resampling_order.json`이 포함된다. 텍스트와 수치 자료에는 동일한 공개 참여자·과제 가명 키를 사용한다. 코딩표의 단위 ID는 가명 키이며, 의미 단위별 원문 대조 구간이나 개별 판정 근거는 제공하지 않는다.

전체 252편의 분석 입력 텍스트에서 인명과 연락처 표기를 점검하여 확인된 31개 구간(인명 21개, 연락용 계정 9개, 전화번호 1개)을 치환하였다. 전화번호는 원래 자릿수와 구분 기호를 유지하고 모든 숫자를 0으로 치환하였다(`0000-0000-0000`). 기관명, 전공, 지명 및 개인 이력은 보존하였다. 완전한 익명 자료가 아닌 가명 처리 자료이며, 문맥에 따른 간접 식별 가능성이 남아 있다. 식별 대응표, 원 참여자·과제 식별자, 직접 식별정보 메타데이터 열, 원본 경로, 원본 Excel·JSONL, 비공개 치환 기록, 자유 서술 판정 근거 및 분석 대화는 제외한다.

텍스트 파일은 명시한 치환을 적용한 실제 분석 입력 사본이다. A 텍스트 1편에는 분석 당시 입력에 포함되어 있던 텍스트 추출 안내 문구가 남아 있다. 손글씨 제출물의 이미지나 축자 전사를 복원한 자료라는 의미는 아니다. 원 입력과 공개 사본을 대조한 결과 자동 지표 6개의 1,512개 값과 F5–F8 지표·구성 개수의 840개 값에 차이가 없었다. 기존 수동 오류 수와 확정 의미 코딩값은 다시 판정하지 않았다.

`reproduce.py --input data/texts_pseudonymized.csv --output new_run/metrics`로 수치 지표를 다시 산출한다. 이어 `data/`의 `meaning_codes.csv`, `resampling_order.json`, `table3_holm_family.json`을 `new_run/metrics/`로 복사하고 `public_statistics.py --data new_run/metrics --output new_run/from_texts`를 실행한다. 전체 명령은 README에 제시하였다. BCa 신뢰구간은 20,000회 재표집, 시드 20260820 및 공개 참여자 가명의 고정 순서를 사용하며, 원 참조 신뢰구간과 상대 허용오차 `1e-8`, 절대 허용오차 `1e-9`에서 대조한다.

표 3의 원 분석에서는 전체 검정 9개를 하나의 묶음으로 Holm 보정하였다. 각주 5는 논문에 보고한 F1–F3의 6개 지표에 대한 보정을 기술한다. 표 3의 기본 출력은 다시 산출한 공개 지표의 보정 전 p값과 원래 묶음의 검정 수 및 공개 지표의 순위를 이용해 기존 보정값을 재현한다. 논문에 보고하지 않은 3개 지표의 이름·측정값·p값은 공개 범위에서 제외한다. 순위 정보는 이 연구 자료의 표 3에 적용하며, 비공개 검정 자체의 독립 재산출은 재현 범위에 포함되지 않는다.

`p_holm_original_9` 열은 표 3의 기존 계산값을, `p_holm_f1_f3` 열은 보고한 6개 지표만 보정한 값을 제시한다. 문장 수는 각각 `p = .0016714150`(게재 표기 `p < .01`)과 `p = .0005571383`이다. F4 전체 검정은 별도의 Friedman 검정으로 분석하며, 지표별 세 쌍의 사후검정에는 각주 5에 따라 Holm 보정을 적용한다. 주제별 전체 검정에는 보고한 6개 지표의 보정 범위를 적용한다.

코드는 MIT, 가명 처리 분석 지표·코딩값·집계표·검증 기록·문서는 CC BY 4.0으로 공개한다. 공개하지 않은 원자료는 적용 대상이 아니다. 연구 결과를 언급할 때에는 관련 논문을, 코드나 자료를 사용할 때에는 해당 버전의 배포본을 인용한다. Zenodo 버전 1.0.0의 기존 DOI https://doi.org/10.5281/zenodo.24191921를 사용한다. 2026-12-05 갱신본의 파일명은 `korean-ai-writing-analysis-v1.0.0-update-20261205.zip`이다.
