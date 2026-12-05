"""Replay paper-scope statistics from pseudonymized numerical/categorical data.

Table 3 defaults to historical nine-test-family Holm replay from released rank
metadata, alongside a separate note-5 six-test column. Topic comparisons retain
six-measure Holm; exact historical topic adjusted p-values are not claimed.
"""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import tempfile
import pandas as pd

HERE=Path(__file__).resolve().parent
DATA_FILES=['text_metrics.csv','source_metrics.csv','meaning_codes.csv','resampling_order.json','table3_holm_family.json']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--reference',type=Path,default=HERE/'reference'/'aggregates')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();data=a.data.resolve();reference=a.reference.resolve();out=a.output.resolve()
    if out.exists():p.error('--output must name a new directory')
    for name in DATA_FILES:
        if not (data/name).is_file():p.error('Missing input: '+name)
    before={n:sha(data/n) for n in DATA_FILES};start=datetime.now(timezone.utc).isoformat()
    out.mkdir(parents=True);tables=out/'tables';tables.mkdir()
    os.environ.setdefault('MPLBACKEND','Agg')
    with tempfile.TemporaryDirectory(prefix='paper-scope-cache-') as cache:
        os.environ.setdefault('MPLCONFIGDIR',cache)
        from rq1_reproduce import reproduce_rq1,compare_rq1
        from rq2_reproduce import reproduce_rq2,compare_rq2,OUTPUT_FILES
        rq1=reproduce_rq1(data,tables);rq2=reproduce_rq2(data,tables)
        check1=compare_rq1(tables,reference);check2=compare_rq2(tables,reference)
    original_bca_reference=reference/OUTPUT_FILES[0]
    original_bca_pass=check2['bca_confidence_limit_comparison']['different_cells']==0
    unchanged=all(sha(data/n)==h for n,h in before.items())
    ok=check1['passed'] and check2['all_statistics_passed'] and unchanged and original_bca_pass
    status='PASS_SCOPED_REPLAY' if ok else 'FAIL'
    report={'status':status,'scope':'paper-scope public numerical statistical replay',
        'started_at_utc':start,'finished_at_utc':datetime.now(timezone.utc).isoformat(),
        'python':platform.python_version(),
        'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scipy','kiwipiepy','kiwipiepy-model']},
        'input_sha256':before,'input_files_unchanged':unchanged,
        'participants':28,'tasks':84,'text_metric_rows':252,'meaning_code_rows':802,
        'generated_tables':len(list(tables.glob('*.csv'))),'nlp_recomputed':False,'manual_coding_changed':False,
        'rq1':rq1,'rq2':rq2,'scoped_reference_comparison':{'rq1':check1,'rq2':check2},
        'original_bootstrap_validation':{'available':original_bca_reference.is_file(),'passed':original_bca_pass},
        'limits':['Table 3 default p_holm_original_9 replays the archived adjustment using historical family size and reported-test ranks. Omitted tests are not independently recomputed.',
                  'The separate p_holm_f1_f3 column uses the six reported tests. Its sentence-count significance band is more stringent than the printed Table 3 band.',
                  'Table 4 uses the six reported F1-F3 tests. Exact agreement with historical topic adjusted p-values is not claimed.',
                  'This numerical replay does not remeasure NLP features from text.',
                  'Computational agreement does not establish annotation validity or intercoder reliability.',
                  'BCa confidence limits use the fixed released pseudonym order and are checked against the unchanged original references.']}
    (out/'validation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':status,'generated_tables':report['generated_tables'],'rq1_scoped_passed':check1['passed'],
        'rq2_deterministic_passed':check2['deterministic_statistics_passed'],'original_bootstrap_passed':original_bca_pass,
        'paper_scope_omnibus_adjusted_p_recalculated':True,
        'table3_historical_holm_passed':check1['table3_historical_holm_all_matched'],
        'table3_default_p_column':'p_holm_original_9','input_files_unchanged':unchanged},indent=2))
    if not ok:raise SystemExit(1)
if __name__=='__main__':main()
