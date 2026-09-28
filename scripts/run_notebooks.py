#!/usr/bin/env python3
"""Execute local notebooks in fresh kernels, checkpoint outputs, and export HTML."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
for key, relative in {
    'IPYTHONDIR': '.local-setup/ipython',
    'JUPYTER_CONFIG_DIR': '.local-setup/jupyter-config',
    'JUPYTER_RUNTIME_DIR': '.local-setup/jupyter-runtime',
    'MPLCONFIGDIR': '.local-setup/matplotlib',
}.items():
    os.environ.setdefault(key, str(ROOT / relative))
    Path(os.environ[key]).mkdir(parents=True, exist_ok=True)
os.environ.setdefault('PFAS_N_JOBS', '4')
os.environ.setdefault('OMP_NUM_THREADS', os.environ['PFAS_N_JOBS'])
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')
os.environ.setdefault('NUMEXPR_NUM_THREADS', '1')

import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter


class LoggingClient(NotebookClient):
    def process_message(self, msg, cell, cell_index):
        if msg['msg_type'] == 'stream':
            print(msg['content'].get('text', ''), end='', flush=True)
        result = super().process_message(msg, cell, cell_index)
        if time.monotonic() - self.last_checkpoint > 15:
            nbformat.write(self.nb, self.checkpoint_path)
            self.last_checkpoint = time.monotonic()
        return result


def run(path, timeout):
    out = ROOT / 'executed' / path.name
    report_path = ROOT / 'results' / path.stem / 'execution.json'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(exist_ok=True)
    nb = nbformat.read(path, as_version=4)
    for cell in nb.cells:
        if cell.cell_type == 'code':
            cell.outputs = []
            cell.execution_count = None
    started = time.monotonic()
    report = {'notebook':path.name, 'status':'running',
              'started_at':datetime.now(timezone.utc).isoformat(),
              'code_cells':sum(c.cell_type == 'code' for c in nb.cells),
              'executed_notebook':str(out.relative_to(ROOT))}
    report_path.write_text(json.dumps(report, indent=2)+'\n')
    print(f'\nSTART {path.name}', flush=True)

    def cell_start(cell, cell_index, **kwargs):
        if cell.cell_type == 'code':
            print(f'[{path.stem}] cell {cell_index + 1}/{len(nb.cells)} started', flush=True)

    def cell_done(cell, cell_index, **kwargs):
        nbformat.write(nb, out)
        print(f'[{path.stem}] cell {cell_index + 1}/{len(nb.cells)} finished', flush=True)

    client = LoggingClient(nb, timeout=timeout, kernel_name='pfas-ml',
                           resources={'metadata':{'path':str(ROOT)}},
                           allow_errors=False, on_cell_start=cell_start,
                           on_cell_executed=cell_done)
    client.checkpoint_path = out
    client.last_checkpoint = time.monotonic()
    try:
        client.execute()
        errors = [o for c in nb.cells if c.cell_type == 'code' for o in c.outputs if o.output_type == 'error']
        if errors:
            raise RuntimeError(f'{len(errors)} notebook errors')
        report['status'] = 'completed'
    except Exception as exc:
        report['status'] = 'failed'
        report['error'] = str(exc)
        traceback.print_exc()
    finally:
        nbformat.write(nb, out)
        report['elapsed_seconds'] = round(time.monotonic()-started, 2)
        report['completed_at'] = datetime.now(timezone.utc).isoformat()
        report['executed_code_cells'] = sum(c.cell_type == 'code' and c.execution_count is not None for c in nb.cells)
        report_path.write_text(json.dumps(report, indent=2)+'\n')
    try:
        html, _ = HTMLExporter(template_name='lab').from_notebook_node(nb)
        out.with_suffix('.html').write_text(html)
    except Exception:
        traceback.print_exc()
    print(f"{report['status'].upper()} {path.name} in {report['elapsed_seconds']}s", flush=True)
    return report['status'] == 'completed'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prefixes', nargs='*', help='Notebook prefixes, e.g. 01 04 (default: all)')
    parser.add_argument('--timeout', type=int, default=14400, help='Maximum seconds per code cell')
    args = parser.parse_args()
    paths = sorted((ROOT / 'notebooks').glob('*.ipynb'))
    if args.prefixes:
        paths = [p for p in paths if any(p.name.startswith(prefix) for prefix in args.prefixes)]
    if not paths:
        parser.error('No notebooks matched')
    success = True
    for path in paths:
        success = run(path, args.timeout) and success
    sys.exit(0 if success else 1)
