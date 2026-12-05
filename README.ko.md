# 한국어 AI 협업 글쓰기 분석 코드와 가명 처리 자료

[English](README.md) · [변수 설명](DATA_DICTIONARY.ko.md) · [자료 공개 범위](DATA_AVAILABILITY.md)

저자: **유환일** · 성균관대학교 · [ORCID](https://orcid.org/0009-0000-9116-9810)

버전 **1.1.0**은 게재 논문의 분석 범위에 해당하는 Python 코드, 가명 처리한 수치·범주 자료 및 분석 입력 텍스트 사본을 제공한다. 텍스트 파일은 84개 과제의 A·B·C를 한 행에 담은 총 252편의 자료이다. 공개 범위 점검일: **2026-12-05**.

**표 3의 재현.** 기본 실행은 기존 9개 검정 기준으로 보정값을 재현한다. 6개 지표만 보정한 값은 별도 열에 수록한다. [공개 범위와 계산 방법](DATA_AVAILABILITY.md)을 참조한다.

이 파일 묶음은 Zenodo 버전 1.0.0의 2026-12-05 갱신본이다. `korean-ai-writing-analysis-v1.0.0-update-20261205.zip`.

## 관련 게재 논문

이 저장소는 다음 게재 논문의 분석에 사용된 Python 코드와 가명 처리 분석 자료를 제공한다. 연구 결과를 언급할 때에는 해당 논문을 인용하고, 공개 코드나 자료를 이용할 때에는 아래의 코드·자료 배포본도 함께 인용한다.

**한국어 참고문헌**

> 유환일. (2026). AI 협업 글쓰기 과정에 나타난 학습자의 산출 및 글쓰기 자원 통합 양상 -학습자 초고·AI 병렬 생성본·최종본의 대응 관계-. *한국어교육, 37*(4), 541–574. https://doi.org/10.18209/iakle.2026.37.4.541

**영어 참고문헌**

> Liu, H. (2026). Patterns of output and textual resource integration in AI collaborative writing among learners of Korean: Correspondences among learner drafts, parallel AI-generated texts, and final texts. *Journal of Korean Language Education, 37*(4), 541–574. https://doi.org/10.18209/iakle.2026.37.4.541

논문 DOI는 게재 논문을, 코드·자료 배포본 DOI는 보존된 공개 코드와 분석 자료를 식별한다.

## 연구 자료와 지표

연구 자료는 중급 한국어 학습자 28명이 2026학년도 1학기에 자기소개, 중고 거래, SNS 게시글 과제를 수행하며 작성한 글이다. 과제마다 학습자 초고(A), AI 생성본(B), 협력 수정을 거친 최종본(C)이 있으며, 전체 규모는 84개 과제, 252편의 텍스트, 802개의 의미 코딩 단위이다. A는 B보다 먼저 작성되었다. 사용한 AI 도구와 프롬프트, A를 AI에 입력했는지 여부는 따로 통제하지 않았다. 따라서 B가 A와 무관하게 생성되었다고 가정하지 않는다.

논문에서 보고하는 F1–F3 자동 산출 지표는 다음 **6개**이다.

| 평가 항목 | 지표 | 지표 수 |
| --- | --- | ---: |
| F1 산출 유창성 | 문자 수·어절 수·문장 수 | 3 |
| F2 어휘 다양성 | MATTR20 | 1 |
| F3 통사 복잡성 | 평균 문장 길이·문장당 서술어 수 | 2 |
| 합계 | | 6 |

F4는 수동으로 코딩한 문법 오류를 100어절당 개수로 나타낸 지표이다. F5–F8은 형태와 출처의 대응 관계를 측정한다. F9는 의미 단위마다 대표 정보 조정 코드를 하나씩 부여하고, F10은 표현 조정 코드를 여러 개 부여할 수 있다. **A/B 공통**은 C의 명제가 A와 B에 모두 나타나는 경우를 가리킨다. **통합**은 명제와 명제 간 관계를 포함하여 두 버전의 내용 요소를 결합한 경우를 말하며, 각 버전에만 있는 정보로 한정하지 않는다. 기존 코딩값은 그대로 유지하였다.

## 파일 구성과 실행 방법

| 경로 | 내용 |
| --- | --- |
| `data/texts_pseudonymized.csv` | 과제 84개별 A·B·C 분석 입력 텍스트 사본과 기존 수동 오류 수 |
| `data/resampling_order.json` | 공개 참여자 가명 28개의 고정 재표집 순서와 BCa 설정 |
| `data/text_metrics.csv` | 텍스트 252편별 가명 키, 논문의 자동 산출 지표 6개, 기존에 코딩한 문법 오류율과 오류 수, 단문 규칙 적용 여부 |
| `data/source_metrics.csv` | 과제 84개별 F5–F8 비율과 관련 유형 수 |
| `data/meaning_codes.csv` | 의미 단위 802개의 가명 키, 의미 출처, F9/F10 코드(원문과 자유 서술 메모는 제외) |
| `paper_metrics.py`, `reproduce.py` | 논문 범위의 전처리 및 공개 분석 입력 텍스트의 지표 재산출 |
| `rq1_reproduce.py`, `rq2_reproduce.py`, `public_statistics.py` | 공개된 수치·범주 자료를 이용한 통계 분석 재현 |
| `reference/aggregates/` | 논문 포함 지표의 기존 참조 결과표 |
| `tests/`, `validation/` | 현재 공개 범위에 대한 검증 결과와 실행 기록 |
| `SHA256SUMS.json`, `파일검증.py` | 배포 파일의 무결성 검사 |

Python 3.12 사용을 권장하며, 아래 명령은 패키지 최상위 폴더에서 실행한다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B 파일검증.py
python -B 검증실행.py --output new_run/synthetic-tests.json
python -B public_statistics.py --output new_run/statistics
```

Windows PowerShell에서는 `.venv\Scripts\Activate.ps1`로 가상환경을 활성화한다. 출력 폴더는 아직 존재하지 않는 새 경로로 지정해야 한다. 통계 재현을 실행하면 표 13개와 `validation_report.json`이 생성된다. 이 과정에서 원문에 대한 NLP 재측정이나 수동 코딩 재판정은 이루어지지 않는다.

## 공개 텍스트에서 지표를 다시 산출하는 방법

`data/texts_pseudonymized.csv`에는 가명 `participant_id`·`task_id`, `genre`, `A_text`·`B_text`·`C_text`와 기존에 부여한 `A_manual_error_count`·`B_manual_error_count`·`C_manual_error_count`가 들어 있다. 먼저 지표 산출 스크립트를 실행하면 입력 파일을 수정하지 않고 새 폴더에 `text_metrics.csv`와 `source_metrics.csv`를 생성한다.

이 새 폴더에서 통계 분석까지 실행하려면 연구자 확정 코딩 파일과 재표집 순서 파일도 복사해야 한다. 아래 가운데 명령이 그 작은 복사 단계이며, 텍스트를 다시 코딩하는 과정은 아니다.

```bash
python -B reproduce.py --input data/texts_pseudonymized.csv --output new_run/metrics
python -c "from pathlib import Path; from shutil import copy2; [copy2(Path('data') / name, Path('new_run/metrics') / name) for name in ('meaning_codes.csv', 'resampling_order.json', 'table3_holm_family.json')]"
python -B public_statistics.py --data new_run/metrics --output new_run/from_texts
```

첫 명령은 공개 텍스트에서 F1–F3 자동 지표 6개, F5–F8 형태 출처 지표와 구성 개수를 산출한다. F4 오류율은 기존 수동 오류 수를 이용한다. 마지막 명령은 새로 산출한 수치와 변경하지 않은 코딩값으로 통계 분석을 실행한다. 출력 폴더는 아직 존재하지 않는 새 경로로 지정한다.

## 텍스트의 출처와 가명 처리

공개 텍스트는 실제 분석에 입력한 자료에서 확인된 인명과 연락처 표기를 치환한 사본이다. 손글씨 제출물의 이미지나 완전한 축자 전사를 뜻하지 않는다. A 텍스트 1편에는 분석 입력에 원래 포함되어 있던 텍스트 추출 안내 문구가 남아 있으며, 공개 준비 과정에서 이를 임의로 삭제하지 않았다.

전체 252편에서 인명과 연락처 표기를 점검하여 확인된 31개 구간을 치환하였다. 구체적으로 인명 21개, 연락용 계정 9개, 전화번호 1개 구간이다. 연락처 대체 표기는 원래 형식과 영문·숫자 등의 문자 수를 유지하며 전화번호는 모든 숫자를 0으로 치환하였다(`0000-0000-0000`). 기관명, 전공, 지명 및 개인 이력은 보존하였다. 치환 범위가 정해진 가명 처리 자료이므로 남아 있는 문맥 정보를 통해 간접적으로 개인을 추정할 가능성까지 제거하였다는 뜻은 아니다. 식별 대응표와 비공개 치환 기록은 배포하지 않는다.

치환 전후 비교에서 자동 지표 6개의 1,512개 값과 F5–F8 지표·구성 개수의 840개 값을 대조하였으며 차이가 없었다. 수동 오류 수와 연구자가 확정한 F9·F10 코딩값은 바꾸지 않았다. 정확한 검증 범위와 결과는 `validation/text_deidentification_validation.json`에 기록하였다. 공개 텍스트에서 지표를 다시 산출하는 과정은 수동 문법 오류나 의미 코딩을 독립적으로 재판정하는 과정과 구별된다.

공개 텍스트는 재현을 위한 자료이다. 가공하지 않은 원본 스프레드시트, 식별 대응표, 치환 전 연락처, 자유 서술 판정 근거 및 분석 대화는 공개 패키지에 추가하지 않는다.

공개 글쓰기 자료에서 지표와 통계표를 차례로 산출하고 참조값과 한 번에 대조하려면 다음 명령을 실행한다.

```bash
python -B verify_text_reproduction.py --output new_run/full_reproduction
```

검증 보고서에 재계산한 Holm 보정 p값을 게재 표의 부등식 및 기존 참조값과 대조한 결과를 제시한다.

## 재계산 범위와 한계

지표는 먼저 텍스트별로 산출한다. 이어서 학습자마다 세 과제의 값을 버전(A·B·C)별로 동일한 가중치를 두어 산술평균하고, 이를 28명의 반복측정 자료로 사용한다. 텍스트를 이어 붙여 다시 측정하지는 않는다. 오류율 역시 텍스트별로 산출한 비율의 평균이며, 오류 수와 어절 수를 각각 합산하여 계산한 비율과는 다르다. 과제 간 비교에는 학습자별 C−A 변화량을 사용한다.

표 3의 원 분석에서는 전체 검정 9개를 하나의 묶음으로 Holm 보정하였다. 각주 5는 논문에 보고한 F1–F3의 6개 지표에 대한 보정을 기술한다. 표 3의 기본 출력은 다시 산출한 공개 지표의 보정 전 p값과 원래 묶음의 검정 수 및 공개 지표의 순위를 이용해 기존 보정값을 재현한다. 논문에 보고하지 않은 3개 지표의 이름·측정값·p값은 공개 범위에서 제외한다. 순위 정보는 이 연구 자료의 표 3에 적용하며, 비공개 검정 자체의 독립 재산출은 재현 범위에 포함되지 않는다.

`p_holm_original_9` 열은 표 3의 기존 계산값을, `p_holm_f1_f3` 열은 보고한 6개 지표만 보정한 값을 제시한다. 문장 수는 각각 `p = .0016714150`(게재 표기 `p < .01`)과 `p = .0005571383`이다. F4 전체 검정은 별도의 Friedman 검정으로 분석하며, 지표별 세 쌍의 사후검정에는 각주 5에 따라 Holm 보정을 적용한다. 주제별 전체 검정에는 보고한 6개 지표의 보정 범위를 적용한다.

F1–F3은 Mauchly 구형성 검정 결과에 따라 Greenhouse–Geisser 보정을 적용하는 반복측정 분산분석(ANOVA)으로 분석하고, F4는 Friedman 검정과 Wilcoxon 사후검정으로 분석한다. MATTR20은 형태소 20개 단위의 이동 창으로 산출한다. 남은 형태소가 1–19개인 텍스트는 텍스트 전체의 TTR을 사용하고, 0개인 텍스트는 결측값으로 처리한다. 이 단문 규칙이 적용된 텍스트는 1편이다. 수동 문법 오류 표지는 형태소 분석기 Kiwi로 판정하지 않는다.

F5·F6·F7은 분모가 각각 A 고유 유형, B 고유 유형, C 전체 유형으로 서로 다르므로 합이 100%가 되는 구성비가 아니다. F8은 `(RB−RA)/(RB+RA)`로 정의하며, 분모가 0인 경우와 결측값은 코드에 명시된 규칙에 따라 처리한다. 형태 바이그램은 문장부호를 제거한 뒤 추출한 형태소 표면형·품사 쌍의 고유 유형 집합이며, 문장 경계를 넘어 구성될 수 있다.

RQ2의 BCa 신뢰구간은 20,000회 재표집, 시드값 20260820 및 `data/resampling_order.json`에 수록한 공개 참여자 가명의 고정 순서를 이용한다. 공개 ID의 문자순 정렬에 의존하지 않고 원 분석의 유한 재표집 순서를 재현한다. 신뢰구간은 변경하지 않은 원 참조 집계표와 상대 허용오차 `1e-8`, 절대 허용오차 `1e-9`에서 대조한다. 계산 결과의 일치가 수동 코딩의 타당성, 코더 간 신뢰도 또는 교육적 인과 효과를 입증하지는 않는다.

## 라이선스와 인용

실행 코드에는 [MIT](LICENSE) 라이선스를, 가명 처리 분석 지표·코딩값·표·검증 기록·설명 문서에는 [CC BY 4.0](LICENSE-DATA.md) 라이선스를 적용한다. 공개하지 않은 원본 학습자 자료에는 이 라이선스가 적용되지 않는다. 글쓰기 텍스트의 이용 범위는 [LICENSE-DATA.md](LICENSE-DATA.md), 인용 정보는 [CITATION.cff](CITATION.cff)에 제시한다.

> Liu, H.-Y. (2026). *Korean AI collaborative writing analysis: Code and pseudonymized analytical data* (Version 1.0.0, 2026-12-05 update) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24191921

최초 배포 파일은 [기존 GitHub 릴리스](https://github.com/yoohy-hub/korean-ai-writing-analysis/releases/tag/v1.0.0)에서 확인할 수 있다.

본문 인용은 **Liu(2026)** 또는 **(Liu, 2026)**으로 표기한다. 연구 결과를 언급할 때는 관련 학술지 논문을 별도로 인용한다.
