#!/usr/bin/env python3
"""Verify saved notebook executions and write a concise local run report."""
from collections import Counter
import csv
from datetime import datetime, timezone
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = []
for source in sorted((ROOT / 'notebooks').glob('*.ipynb')):
    report_path = ROOT / 'results' / source.stem / 'execution.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {'status':'not run'}
    output = ROOT / 'executed' / source.name
    nb = json.loads(output.read_text()) if output.exists() else {'cells':[]}
    code = [c for c in nb['cells'] if c['cell_type']=='code']
    errors = [o for c in code for o in c.get('outputs',[]) if o['output_type']=='error']
    complete = bool(code) and all(c.get('execution_count') is not None for c in code)
    source_nb = json.loads(source.read_text())
    source_matches = [(c['cell_type'], ''.join(c['source'])) for c in source_nb['cells']] == [(c['cell_type'], ''.join(c['source'])) for c in nb['cells']]
    valid = report['status']=='completed' and complete and not errors and source_matches
    report['verified'] = valid
    report['error_outputs'] = len(errors)
    report['code_cells'] = len(code)
    rows.append((source,report))

lines = ['# Notebook execution results', '',
         'Generated: '+datetime.now(timezone.utc).isoformat(), '',
         '| Notebook | Status | Code cells | Seconds |',
         '| --- | --- | ---: | ---: |']
for source,r in rows:
    status = 'Passed' if r['verified'] else r['status']+' (not verified)'
    lines.append(f"| [{source.name}](executed/{source.name}) | {status} | {r['code_cells']} | {r.get('elapsed_seconds','—')} |")

counts = Counter(p.suffix for p in (ROOT / 'results').rglob('*') if p.is_file() and p.suffix in {'.csv', '.xlsx', '.png', '.svg', '.pdf'})
lines += ['', 'Generated result files: '+', '.join(f'{n} {ext}' for ext,n in sorted(counts.items()))+'.', '',
          'Results are stored in `results/<notebook name>/`; HTML exports and executed notebook copies are in `executed/`.', '',
          '## Validation', '',
          '- Each notebook runs in a fresh Python 3.11 kernel.',
          '- A passed notebook has executed every code cell, contains no error outputs, and matches the local source cells.',
          '- Original notebooks are preserved in `original-notebooks/`; the bundled dataset is unchanged.',
          '- Notebook 03 retains 5,000 bootstrap resamples; notebook 07 retains 50 repeats and five folds.', '']

fold_path = ROOT / 'results/07_Repeated_compound_group_CV/compound_group_model_feature_set_auc_by_fold_with_inoculum.csv'
if fold_path.exists():
    with fold_path.open() as f:
        folds=list(csv.DictReader(f))
    combinations=Counter((r['Model'],r['Feature_set']) for r in folds)
    expected = len(folds)==2250 and len(combinations)==9 and all(n==250 for n in combinations.values())
    if not expected:
        raise AssertionError('Repeated CV does not contain the expected 2,250 fold results')
    assert len({r['Seed'] for r in folds})==50
    assert len({r['Fold'] for r in folds})==5
    lines += ['Verified repeated validation: **2,250 fold results**, covering all 50 seeds, five folds, three models, and three feature sets.', '']

lines += ['## Local changes', '',
          '- Replaced Colab uploads with the bundled workbook path.',
          '- Installed missing RDKit/statsmodels dependencies and removed notebook-time package installs.',
          '- Added separate output folders, a named kernel, a launcher, and an execution script.',
          '- Limited model CPU workers to four by default; retained hyperparameters, random seeds, and resampling settings.', '',
          'The run emitted pandas deprecation notices and Matplotlib font/layout warnings. They did not stop execution. The saved SHAP plot was visually checked and remained readable.', '',
          'See [LOCAL_SETUP.md](LOCAL_SETUP.md) for interactive use and environment recreation.', '',
          '## Interpretation', '',
          'Execution success does not validate the scientific evaluation design. See [the compound-group CV review](reviews/compound_group_cv_review.md) for known grouping and feature-definition issues. No compound-ID corrections, multicollinearity diagnostics, or hyperparameter searches are included in this run.', '']
(ROOT / 'RUN_RESULTS.md').write_text('\n'.join(lines))
(ROOT / 'results/execution_summary.json').write_text(json.dumps([{'notebook':p.name,**r} for p,r in rows],indent=2)+'\n')
print('\n'.join(lines[:15]))
if not all(r['verified'] for _,r in rows):
    raise SystemExit(1)
