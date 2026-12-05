"""Replay the published six F1–F3 measures and manually coded F4.

Table 3 defaults to historical Holm adjustment using the archived family size
and ranks of the six reported tests; omitted test names, measurements and
p-values are not required or distributed. The note-5 six-measure Holm values
remain a separate column. Fixed ranks apply only to this release's numerical
measurements. Topic comparisons use six-measure Holm; F4 remains separate.
"""
from __future__ import annotations

from itertools import combinations
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from common_statistics import friedman_test, holm_adjust, paired_tests, rm_anova, save_csv

VERSIONS = ['A', 'B', 'C']
GENRES = ['자기소개서', '중고거래 글', 'SNS 글']
METRICS = {
    'characters': '문자수',
    'eojeols': '어절수',
    'sentences': '문장수',
    'mattr20': 'MATTR20',
    'mean_sentence_length': '평균문장길이',
    'predicates_per_sentence': '문장당서술어수',
}
F4 = 'manual_errors_per_100_eojeols'
F4_LABEL = '문법오류율_1차'
OUTPUT_FILES = [
    'RQ1_ABC_six_measures.csv',
    'RQ1_ABC_pairwise.csv',
    'RQ1_F4_ABC.csv',
    'RQ1_F4_pairwise.csv',
    'RQ1_topic_seven_measures.csv',
    'RQ1_topic_pairwise.csv',
]
REF_ABC = 'RQ1_13_제4장_A_B_C_통합통계표.csv'
REF_F4 = 'RQ1_20_F4_ABC_Friedman.csv'
REF_F4_PAIR = 'RQ1_21_F4_ABC_Wilcoxon.csv'
REF_TOPIC = 'RQ1_23_확정주검정_유형효과.csv'
TABLE3_FAMILY_FILE = 'table3_holm_family.json'
HERE = Path(__file__).resolve().parent


def validate_input(frame):
    required = {'participant_id', 'task_id', 'genre', 'version', *METRICS, F4}
    optional = {'manual_error_count', 'mattr_short_ttr'}
    if required - set(frame.columns):
        raise ValueError('Required manuscript-scope numeric columns are missing')
    if set(frame.columns) - required - optional:
        raise ValueError('Unexpected input columns outside the public manuscript scope')
    if len(frame) != 252 or frame.participant_id.nunique() != 28 or frame.task_id.nunique() != 84:
        raise ValueError('Expected 252 texts, 28 participants and 84 tasks')
    if set(frame.version) != set(VERSIONS) or set(frame.genre) != set(GENRES):
        raise ValueError('Unexpected version or genre labels')
    if frame.duplicated(['task_id', 'version']).any():
        raise ValueError('Duplicate task-version rows')
    if not frame.groupby(['participant_id', 'genre']).size().eq(3).all():
        raise ValueError('Expected all three versions for each participant and genre')
    values = frame[[*METRICS, F4]].apply(pd.to_numeric, errors='coerce')
    if values.isna().any().any() or not np.isfinite(values.to_numpy()).all():
        raise ValueError('Manuscript measures must contain finite numeric values')


def task_values(frame, metric):
    return frame.pivot(index=['participant_id', 'task_id', 'genre'],
                       columns='version', values=metric).reindex(columns=VERSIONS).dropna()


def descriptive(wide, columns):
    result = {'n': len(wide)}
    for column in columns:
        result[column + '_M'] = wide[column].mean()
        result[column + '_SD'] = wide[column].std(ddof=1)
    return result


def anova_summary(wide):
    result = rm_anova(wide)
    gg = bool(np.isfinite(result['Mauchly_p']) and result['Mauchly_p'] < .05)
    return {'test': 'repeated-measures ANOVA', 'statistic': result['F'],
            'df1': result['GG_df1'] if gg else result['df1'],
            'df2': result['GG_df2'] if gg else result['df2'],
            'p_uncorrected': result['판정_p'],
            'effect_size': result['부분_eta2'], 'effect_size_type': 'partial eta squared',
            'mauchly_p': result['Mauchly_p'], 'gg_epsilon': result['GG_epsilon'],
            'gg_applied': gg}


def friedman_summary(wide):
    result = friedman_test(wide)
    return {'test': 'Friedman', 'statistic': result['chi2'], 'df1': result['df'],
            'df2': np.nan, 'p_uncorrected': result['p'], 'effect_size': result['Kendall_W'],
            'effect_size_type': 'Kendall W', 'mauchly_p': np.nan,
            'gg_epsilon': np.nan, 'gg_applied': False}


def t_pairs(wide, conditions, metric):
    pairs = paired_tests(wide, conditions)
    rows = []
    for _, row in pairs.iterrows():
        rows.append({'metric': metric, 'before': row['앞조건'], 'after': row['뒤조건'],
                     'n': row['n'], 'before_M': row['앞평균'], 'after_M': row['뒤평균'],
                     'mean_difference_after_minus_before': row['평균차'],
                     'ci95_low': row['95CI_하한'], 'ci95_high': row['95CI_상한'],
                     'test': 'paired t', 'statistic': row['t'], 'df': row['t_df'],
                     'p_raw': row['t_p'], 'p_holm_within_measure': row['t_Holm_p'],
                     'effect_size': row['Cohen_dz'], 'effect_size_type': 'Cohen dz'})
    return rows


def wilcoxon_pairs(wide, conditions, metric, remove_zero_before_test=False):
    rows = []
    for before, after in combinations(conditions, 2):
        difference = wide[after] - wide[before]
        nonzero = difference[difference != 0]
        if remove_zero_before_test:
            test = stats.wilcoxon(nonzero, zero_method='wilcox', alternative='two-sided')
        else:
            test = stats.wilcoxon(wide[after], wide[before], zero_method='wilcox')
        ranks = stats.rankdata(abs(nonzero))
        positive = ranks[nonzero.to_numpy() > 0].sum()
        negative = ranks[nonzero.to_numpy() < 0].sum()
        effect = float((positive - negative) / (positive + negative)) if positive + negative else 0.0
        rows.append({'metric': metric, 'before': before, 'after': after, 'n': len(wide),
                     'before_M': wide[before].mean(), 'after_M': wide[after].mean(),
                     'mean_difference_after_minus_before': difference.mean(),
                     'median_difference_after_minus_before': difference.median(),
                     'test': 'Wilcoxon', 'statistic': float(test.statistic),
                     'p_raw': float(test.pvalue), 'effect_size': effect,
                     'effect_size_type': 'rank-biserial correlation'})
    for row, adjusted in zip(rows, holm_adjust([row['p_raw'] for row in rows])):
        row['p_holm_within_measure'] = adjusted
    return rows


def replay_table3_holm(frame, abc_rows, data_dir):
    """Replay this release's Table 3 adjustment from public tests and fixed ranks.

    In the archived family the unreported preceding weighted term does not
    dominate any reported result. This condition was checked against the
    archived analysis during release preparation. Later unreported ranks do
    not affect earlier reported tests. These are study-specific metadata,
    not a generic Holm implementation for altered or external observations.
    """
    metadata_path = Path(data_dir) / TABLE3_FAMILY_FILE
    metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
    if set(metadata) != {'historical_family_size', 'reported_test_ranks'}:
        raise ValueError('Unexpected Table 3 rank metadata fields')
    family_size = metadata['historical_family_size']
    ranks = metadata['reported_test_ranks']
    if type(family_size) is not int or family_size != 9:
        raise ValueError('Historical Table 3 family size must be 9')
    if not isinstance(ranks, dict) or set(ranks) != set(METRICS):
        raise ValueError('Table 3 ranks must cover exactly the six reported measures')
    if any(type(rank) is not int or not 1 <= rank <= family_size for rank in ranks.values()):
        raise ValueError('Table 3 ranks must be one-based family positions')
    if len(set(ranks.values())) != len(ranks):
        raise ValueError('Table 3 ranks must be unique')

    # Compare the measured cells rather than CSV bytes: remeasurement can
    # serialize an identical floating-point quantity with a different spelling.
    keys = ['participant_id', 'task_id', 'genre', 'version']
    baseline = pd.read_csv(HERE / 'data' / 'text_metrics.csv', encoding='utf-8-sig')
    expected = baseline.set_index(keys).sort_index()
    actual = frame.set_index(keys).sort_index()
    if not actual.index.is_unique or not expected.index.is_unique or not actual.index.equals(expected.index):
        raise ValueError('Historical Table 3 ranks are restricted to the released sample')
    if not np.allclose(actual[list(METRICS)].to_numpy(dtype=float),
                       expected[list(METRICS)].to_numpy(dtype=float),
                       rtol=1e-12, atol=1e-12, equal_nan=False):
        raise ValueError('Historical Table 3 ranks cannot be applied to altered measurements')

    reference = pd.read_csv(HERE / 'reference' / 'aggregates' / REF_ABC,
                            encoding='utf-8-sig').set_index('지표')
    rows = {row['metric']: row for row in abc_rows}
    for metric, label in METRICS.items():
        archived = reference.loc[label]
        expected_raw = stats.f.sf(archived['F'], archived['df1'], archived['df2'])
        if not np.isclose(rows[metric]['p_uncorrected'], expected_raw,
                          rtol=1e-8, atol=1e-12):
            raise ValueError('Table 3 raw p-value differs from the archived public test')
    rank_order = sorted(METRICS, key=ranks.__getitem__)
    p_order = sorted(METRICS, key=lambda metric: rows[metric]['p_uncorrected'])
    if rank_order != p_order:
        raise ValueError('Reported raw p ordering is incompatible with archived Table 3 ranks')
    running = 0.0
    for metric in rank_order:
        row = rows[metric]
        weighted = (family_size - ranks[metric] + 1) * row['p_uncorrected']
        running = min(1.0, max(running, weighted))
        row['p_holm_original_9'] = running
        row['historical_family_rank'] = ranks[metric]
    return {'metadata_file': TABLE3_FAMILY_FILE, 'historical_family_size': family_size,
            'reported_test_ranks': ranks, 'default_column': 'p_holm_original_9',
            'separate_note5_column': 'p_holm_f1_f3',
            'scope_guard': 'Released sample keys, six measurement cells and archived raw p-values',
            'auxiliary_test_values_distributed': False,
            'auxiliary_tests_independently_recomputed': False,
            'omitted_preceding_weighted_terms': 'Checked not to determine reported maxima during release preparation'}


def reproduce_rq1(data_dir: Path, output_dir: Path) -> dict:
    frame = pd.read_csv(Path(data_dir) / 'text_metrics.csv', encoding='utf-8-sig')
    validate_input(frame)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    abc_rows, abc_pairs, topic_rows, topic_pairs = [], [], [], []
    for metric in METRICS:
        task = task_values(frame, metric)
        learner = task.groupby(level='participant_id')[VERSIONS].mean()
        abc_rows.append({'metric': metric, **descriptive(learner, VERSIONS), **anova_summary(learner)})
        abc_pairs.extend(t_pairs(learner, VERSIONS, metric))
        delta = (task.C - task.A).reset_index(name='delta').pivot(
            index='participant_id', columns='genre', values='delta').reindex(columns=GENRES)
        topic_rows.append({'metric': metric, **descriptive(delta, GENRES), **anova_summary(delta)})
        topic_pairs.extend(t_pairs(delta, GENRES, metric))
    for rows in (abc_rows, topic_rows):
        adjusted = holm_adjust([row['p_uncorrected'] for row in rows])
        for row, p_adjusted in zip(rows, adjusted):
            row['p_holm_f1_f3'] = p_adjusted
    table3_replay = replay_table3_holm(frame, abc_rows, data_dir)
    task = task_values(frame, F4)
    learner = task.groupby(level='participant_id')[VERSIONS].mean()
    f4_rows = [{'metric': F4, **descriptive(learner, VERSIONS), **friedman_summary(learner)}]
    f4_pairs = wilcoxon_pairs(learner, VERSIONS, F4)
    delta = (task.C - task.A).reset_index(name='delta').pivot(
        index='participant_id', columns='genre', values='delta').reindex(columns=GENRES)
    topic_rows.append({'metric': F4, **descriptive(delta, GENRES), **friedman_summary(delta)})
    topic_pairs.extend(wilcoxon_pairs(delta, GENRES, F4, remove_zero_before_test=True))
    tables = [abc_rows, abc_pairs, f4_rows, f4_pairs, topic_rows, topic_pairs]
    for filename, rows in zip(OUTPUT_FILES, tables):
        save_csv(pd.DataFrame(rows), output_dir / filename)
    return {'mode': 'paper_scope_with_table3_historical_holm_replay', 'participants': 28, 'tasks': 84,
            'texts': 252, 'automated_manuscript_measures': 6, 'manual_accuracy_measures': 1,
            'outputs': OUTPUT_FILES, 'nlp_recomputed': False, 'manual_coding_changed': False,
            'omnibus_adjusted_p_recalculated': True,
            'holm_omnibus_family_sizes': {'ABC_historical': 9, 'ABC_note5_F1_F3': 6, 'genre_F1_F3': 6},
            'table3_historical_holm_replay': table3_replay,
            'f4_omnibus': 'Separate Friedman test',
            'holm_pairwise_family_size_per_measure': 3}


def compare_rq1(output_dir: Path, reference_dir: Path) -> dict:
    output_dir, reference_dir = Path(output_dir), Path(reference_dir)
    abc = pd.read_csv(output_dir / OUTPUT_FILES[0]).set_index('metric')
    abc_pairs = pd.read_csv(output_dir / OUTPUT_FILES[1])
    f4 = pd.read_csv(output_dir / OUTPUT_FILES[2]).iloc[0]
    f4_pairs = pd.read_csv(output_dir / OUTPUT_FILES[3])
    topic = pd.read_csv(output_dir / OUTPUT_FILES[4]).set_index('metric')
    topic_pairs = pd.read_csv(output_dir / OUTPUT_FILES[5])
    ref_abc = pd.read_csv(reference_dir / REF_ABC, encoding='utf-8-sig').set_index('지표')
    ref_f4 = pd.read_csv(reference_dir / REF_F4, encoding='utf-8-sig').iloc[0]
    ref_f4_pairs = pd.read_csv(reference_dir / REF_F4_PAIR, encoding='utf-8-sig')
    ref_topic = pd.read_csv(reference_dir / REF_TOPIC, encoding='utf-8-sig').set_index('지표')
    if set(ref_abc.index) != set(METRICS.values()) or set(ref_topic.index) != {*METRICS.values(), F4_LABEL}:
        raise ValueError('Reference tables must contain only manuscript measures')
    comparisons = []
    def check(label, got, expected):
        comparisons.append({'check': label, 'passed': bool(np.isclose(got, expected, rtol=1e-8, atol=1e-9, equal_nan=True))})
    abc_reference_raw = [stats.f.sf(ref_abc.loc[label, 'F'], ref_abc.loc[label, 'df1'],
                                  ref_abc.loc[label, 'df2']) for label in METRICS.values()]
    genre_reference_raw = [ref_topic.loc[label, '원p'] for label in METRICS.values()]
    abc_expected = dict(zip(METRICS, holm_adjust(abc_reference_raw)))
    genre_expected = dict(zip(METRICS, holm_adjust(genre_reference_raw)))
    for metric, label in METRICS.items():
        got, ref = abc.loc[metric], ref_abc.loc[label]
        check(metric + ': ABC archived-family Holm p', got['p_holm_original_9'], ref['Holm_p'])
        check(metric + ': ABC six-measure Holm p', got['p_holm_f1_f3'], abc_expected[metric])
        check(metric + ': ABC n', got['n'], ref['n'])
        for version in VERSIONS:
            for stat in ['M', 'SD']:
                column = version + '_' + stat
                check(metric + ': ABC ' + column, got[column], ref[column])
        for actual, stored in [('statistic', 'F'), ('df1', 'df1'), ('df2', 'df2'), ('effect_size', '부분_eta2')]:
            check(metric + ': ABC ' + actual, got[actual], ref[stored])
        # The reference reports F and its reported degrees of freedom; its
        # corresponding p is independently reconstructed without multiplicity.
        check(metric + ': ABC omnibus unadjusted p', got['p_uncorrected'], stats.f.sf(ref['F'], ref['df1'], ref['df2']))
        for _, pair in abc_pairs[abc_pairs.metric == metric].iterrows():
            column = pair['before'] + '-' + pair['after'] + '_Holm_p'
            check(metric + ': ABC pair ' + pair['before'] + pair['after'], pair['p_holm_within_measure'], ref[column])
    check('F4: ABC n', f4['n'], ref_f4['n'])
    for version in VERSIONS:
        for stat in ['M', 'SD']:
            column = version + '_' + stat
            check('F4: ABC ' + column, f4[column], ref_f4[column])
    for actual, stored in [('statistic', 'chi2'), ('df1', 'df'), ('p_uncorrected', 'p'), ('effect_size', 'Kendall_W')]:
        check('F4: ABC ' + actual, f4[actual], ref_f4[stored])
    for _, pair in f4_pairs.iterrows():
        ref = ref_f4_pairs.loc[ref_f4_pairs['비교'] == pair['before'] + '–' + pair['after']].iloc[0]
        for actual, stored in [('statistic', 'Wilcoxon_W'), ('p_raw', 'p_raw'), ('p_holm_within_measure', 'p_holm'), ('effect_size', 'rank_biserial')]:
            check('F4: ABC pair ' + pair['before'] + pair['after'] + ' ' + actual, pair[actual], ref[stored])
    names = {**METRICS, F4: F4_LABEL}
    prefixes = {'자기소개서': '자기소개서', '중고거래 글': '중고거래', 'SNS 글': 'SNS'}
    for metric, label in names.items():
        got, ref = topic.loc[metric], ref_topic.loc[label]
        if metric in METRICS:
            check(metric + ': topic six-measure Holm p', got['p_holm_f1_f3'], genre_expected[metric])
        else:
            check('F4: separate topic Friedman test', got['p_holm_f1_f3'], np.nan)
        check(metric + ': topic n', got['n'], ref['n'])
        for genre, prefix in prefixes.items():
            for stat in ['M', 'SD']:
                check(metric + ': topic ' + genre + '_' + stat, got[genre + '_' + stat], ref[prefix + '_' + stat])
        for actual, stored in [('statistic', '통계량'), ('df1', 'df1'), ('df2', 'df2'), ('p_uncorrected', '원p'), ('effect_size', '효과크기')]:
            check(metric + ': topic ' + actual, got[actual], ref[stored])
        for _, pair in topic_pairs[topic_pairs.metric == metric].iterrows():
            column = pair['after'] + ' - ' + pair['before'] + ' | Holm p'
            check(metric + ': topic pair ' + pair['before'] + pair['after'], pair['p_holm_within_measure'], ref[column])
    # Transcribed p-value thresholds from Tables 3 and 4 of the published PDF.
    # Thresholds are checked independently of significance-star categories.
    table3_thresholds = {metric: .001 for metric in METRICS}
    table3_thresholds['sentences'] = .01
    bounds = [
        ('3', metric, float(abc.loc[metric, 'p_holm_original_9']), threshold)
        for metric, threshold in table3_thresholds.items()
    ]
    bounds.extend([
        ('3', F4, float(f4['p_uncorrected']), .001),
        ('4', 'predicates_per_sentence', float(topic.loc['predicates_per_sentence', 'p_holm_f1_f3']), .05),
    ])
    printed_comparison = [
        {'table': table, 'metric': metric, 'computed_p': p,
         'p_source_column': ('p_holm_original_9' if table == '3' and metric in METRICS
                             else 'p_uncorrected' if metric == F4 else 'p_holm_f1_f3'),
         'published_upper_bound': limit, 'within_published_bound': p < limit,
         'same_significance_band': p < limit and p >= {
             .001: 0, .01: .001, .05: .01
         }[limit]}
        for table, metric, p, limit in bounds
    ]
    archived_differences = [
        {'comparison': comparison, 'metric': metric, 'computed_p_holm_f1_f3': float(computed),
         'archived_p': float(archived)}
        for comparison, computed_table, archived_table, archived_column in (
            ('ABC', abc, ref_abc, 'Holm_p'), ('genre', topic, ref_topic, '전체_Holm_p')
        )
        for metric, label in METRICS.items()
        for computed, archived in [
            (computed_table.loc[metric, 'p_holm_f1_f3'], archived_table.loc[label, archived_column])
        ]
        if not np.isclose(computed, archived, rtol=1e-8, atol=1e-12)
    ]
    table3_historical = [
        {'metric': metric, 'computed_p_holm_original_9': float(abc.loc[metric, 'p_holm_original_9']),
         'archived_p': float(ref_abc.loc[label, 'Holm_p']),
         'absolute_difference': abs(float(abc.loc[metric, 'p_holm_original_9']) - float(ref_abc.loc[label, 'Holm_p'])),
         'passed': bool(np.isclose(abc.loc[metric, 'p_holm_original_9'], ref_abc.loc[label, 'Holm_p'], rtol=1e-8, atol=1e-12))}
        for metric, label in METRICS.items()
    ]
    failures = [comparison['check'] for comparison in comparisons if not comparison['passed']]
    return {'passed': not failures and all(row['within_published_bound'] for row in printed_comparison)
                       and all(row['passed'] for row in table3_historical),
            'checked_numeric_cells': len(comparisons),
            'tolerance': {'relative': 1e-8, 'absolute': 1e-9}, 'failed_checks': failures,
            'omnibus_adjusted_p_recalculated': True,
            'published_omnibus_p_comparison': printed_comparison,
            'published_table3_default_column': 'p_holm_original_9',
            'table3_historical_holm_comparison': table3_historical,
            'table3_historical_holm_all_matched': all(row['passed'] for row in table3_historical),
            'table4_adjustment': 'Six reported F1-F3 measures; not an exact replay of the archived broader topic family',
            'archived_omnibus_adjusted_p_differences': archived_differences,
            'archived_differences_column': 'p_holm_f1_f3 (separate six-measure scope)',
            'scope': 'Descriptive and test statistics, effect sizes, historical Table 3 Holm replay, separate note-5 six-measure Holm, and within-measure pairwise Holm. Topic six-measure Holm is not claimed to equal historical topic adjusted p-values.'}
