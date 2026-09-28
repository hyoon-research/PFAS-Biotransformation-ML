"""Create local notebooks from preserved, unmodified Colab originals."""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINALS = ROOT / 'original-notebooks'
ORIGINALS.mkdir(exist_ok=True)

for path in sorted((ROOT / 'notebooks').glob('*.ipynb')):
    original = ORIGINALS / path.name
    if not original.exists():
        shutil.copy2(path, original)
    nb = json.loads(original.read_text())
    for cell in nb['cells']:
        if cell['cell_type'] != 'code':
            continue
        source = ''.join(cell['source'])
        source = re.sub(r'^from google\.colab import files\s*\n', '', source, flags=re.M)
        source = source.replace('uploaded = files.upload()\nxlsx_path = list(uploaded.keys())[0]',
                                '# xlsx_path is configured in the local setup cell above.')
        source = re.sub(r'^!pip[^\n]*', '# Dependencies are installed in the project .venv.', source, flags=re.M)
        source = source.replace('n_jobs=-1', 'n_jobs=PFAS_N_JOBS')
        source = source.replace('try:\n    import shap\nexcept ImportError:\n    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "shap"])\n    import shap', 'import shap')
        source = source.replace('for seed in range(1, n_repeats + 1):\n',
                                'for seed in range(1, n_repeats + 1):\n    print(f"Starting repeat {seed}/{n_repeats}", flush=True)\n')
        cell['source'] = source.splitlines(keepends=True)
        cell['outputs'] = []
        cell['execution_count'] = None
        cell['metadata'].pop('execution', None)
    setup = f'''# Local environment, data, and output paths (run this cell first).
import os
from pathlib import Path

_project_candidates = [Path.cwd(), *Path.cwd().parents]
PROJECT_ROOT = next(
    (p for p in _project_candidates if (p / "requirements-local.txt").is_file()
     and (p / "data").is_dir()), None
)
if PROJECT_ROOT is None:
    raise RuntimeError("Start Jupyter from the PFAS-Biotransformation-ML-main folder.")
xlsx_path = PROJECT_ROOT / "data" / "PFAS_biotransformation_entry_level_template_V3.xlsx"
if not xlsx_path.is_file():
    raise FileNotFoundError(xlsx_path)
OUTPUT_DIR = PROJECT_ROOT / "results" / "{path.stem}"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
os.chdir(OUTPUT_DIR)
PFAS_N_JOBS = int(os.environ.get("PFAS_N_JOBS", "4"))
os.environ.setdefault("OMP_NUM_THREADS", str(PFAS_N_JOBS))
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".local-setup" / "matplotlib"))
%matplotlib inline
print(f"Dataset: {{xlsx_path}}")
print(f"Outputs: {{OUTPUT_DIR}}")
'''
    nb['cells'].insert(1, {'cell_type':'markdown','metadata':{},'source':[
        'Local version: uses the bundled dataset and saves files in `results/'+path.stem+'`. ',
        'Original analysis and full resampling settings are retained. ',
        'Select **Python (PFAS ML)** and run all cells.\n']})
    nb['cells'].insert(2, {'cell_type':'code','metadata':{},'source':setup.splitlines(keepends=True),
                          'outputs':[],'execution_count':None})
    nb['metadata']['kernelspec'] = {'display_name':'Python (PFAS ML)','language':'python','name':'pfas-ml'}
    nb['metadata'].pop('widgets', None)
    path.write_text(json.dumps(nb, indent=1, ensure_ascii=False)+'\n')
    print('Adapted:', path.name)
