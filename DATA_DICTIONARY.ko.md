# 공개 분석 자료 변수 설명

버전 1.1.0은 분석 입력 텍스트 사본 84행(A·B·C 총 252편), 수치·범주 CSV 3개 및 재표집 순서 JSON을 제공한다. 보존한 측정값과 연구자 확정 판정값은 변경하지 않았다. 빈 셀은 결측값이며 0으로 대체하지 않는다.

## 공통 키

- `participant_id`: 28명의 무작위 가명 키.
- `task_id`: 학습자×주제 84과제의 무작위 가명 키.
- `genre`: 자기소개서·중고거래 글·SNS 글.
- `version`: A 초고·B AI 생성본·C 협력 수정 최종본.
- `unit_id`: 의미 단위의 무작위 가명 키.

## texts_pseudonymized.csv — 84행, A·B·C 총 252편

| 열 | 내용 |
| --- | --- |
| participant_id | 기존 수치 자료와 동일한 참여자 가명 키 |
| task_id | 기존 수치 자료와 동일한 과제 가명 키 |
| genre | 자기소개서·중고거래 글·SNS 글 |
| A_text | 가명 처리한 학습자 초고 분석 입력 사본 |
| B_text | 가명 처리한 AI 생성본 분석 입력 사본 |
| C_text | 가명 처리한 최종본 분석 입력 사본 |
| A_manual_error_count | 초고에 기존에 부여한 수동 문법 오류 수 |
| B_manual_error_count | AI 생성본에 기존에 부여한 수동 문법 오류 수 |
| C_manual_error_count | 최종본에 기존에 부여한 수동 문법 오류 수 |

원문에서 확인된 인명과 연락처 표기는 가명 또는 대체표기로 치환하였다. 기관명, 전공, 지명 및 개인 이력은 보존하므로 완전한 익명 자료를 뜻하지 않는다. 전화번호는 원래 자릿수와 구분 기호를 유지하고 모든 숫자를 0으로 치환하였다(`0000-0000-0000`). 분석 입력에 포함된 전사·출력 안내 문구는 임의로 삭제하지 않았다. 식별 대응표와 치환 전 연락처는 배포하지 않는다.

## resampling_order.json — 28명 재표집 순서

- `schema_version`: 메타데이터 형식 버전.
- `participant_order`: 공개 참여자 가명 28개로 구성된 고정 순서. 원 식별자나 이름을 포함하지 않는다.
- `bootstrap`: BCa 신뢰수준·재표집 횟수·시드 등 실행 설정.
- `description`: 이 순서의 계산상 용도에 대한 설명.

BCa 신뢰구간 재현 시 공개 가명 ID를 문자순으로 다시 정렬하는 대신 이 순서를 사용한다. 원 참조 신뢰구간과의 대조에는 상대 허용오차 `1e-8`, 절대 허용오차 `1e-9`를 적용한다.

## text_metrics.csv — 252행

| 열 | 내용 |
| --- | --- |
| characters | F1 문자·숫자 수 |
| eojeols | F1 한글·영문·숫자를 포함한 공백 단위 어절 수 |
| sentences | F1 Kiwi 문장 수 |
| mattr20 | F2 20형태소 창의 유형/토큰 평균. 단문은 TTR |
| mean_sentence_length | F3 문장당 어절 수 |
| predicates_per_sentence | F3 문장당 서술어 수 |
| manual_errors_per_100_eojeols | F4 기존 수동 문법 오류의 100어절당 비율 |
| manual_error_count | 기존 수동 문법 오류 수 |
| mattr_short_ttr | 단문 TTR 대체 여부 |

F1~F3 자동 지표는 총 6개이다. 오류 수와 단문 상태는 지표 산출을 설명하는 값이며 별도의 자동 지표로 세지 않는다.

## source_metrics.csv — 84행

`retention_ra`, `borrowing_rb`, `novelty_nc`는 0~1 비율이고 `proximity_p`는 `(RB−RA)/(RB+RA)`이다. `a_unique_bigrams`, `b_unique_bigrams`, `c_bigrams`는 각 분모의 유형 수, `a_retained_bigrams`, `b_borrowed_bigrams`, `c_new_bigrams`는 각 분자의 유형 수이다. 개별 바이그램 목록은 별도 파일로 배포하지 않으며, 공개 텍스트와 측정 코드에서 다시 산출할 수 있다.

## meaning_codes.csv — 802행

`meaning_source`는 기존 의미 출처 판정, `f9`는 단위별 하나의 대표 정보 조정 코드, `f10_codes`는 `|`로 구분한 복수 표현 조정 코드이다. 같은 단위의 중복 F10 코드는 한 번만 센다. 이 코딩표에는 의미 단위별 원문·대응문·자유 서술·이름 대응표를 포함하지 않는다. 별도 공개 텍스트는 과제 수준의 A·B·C 분석 입력 사본이며, 코딩표의 무작위 단위 키를 개별 원문 구간으로 연결하는 표는 제공하지 않는다. 공통과 통합의 구분은 README를 참조한다.

## 참조 통계

`p_uncorrected`는 다중검정 Holm 보정 이전 p값이다. 구형성 위반 시에는 Greenhouse–Geisser 보정을 반영한다. `p_holm_original_9`는 표 3의 기존 전체 검정 보정값이다. `p_holm_f1_f3`는 F1–F3의 여섯 전체 검정에 Holm 보정을 적용한 값이며, F4는 별도의 Friedman 전체 검정 p값을 사용한다. 지표별 세 사후검정의 보정 p값은 `p_holm_within_measure` 열에 수록한다. 기존 참조표 값과의 차이는 검증 보고서에 기록한다.
