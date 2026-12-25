"""Run inside ChimeraX: runscript /absolute/path/to/fetch_sources.py.

Downloads public reference data only. Existing nonempty files are reused.
"""
from pathlib import Path
import datetime, hashlib, json, shutil, urllib.request

ROOT = Path(__file__).resolve().parents[1]
records = []
entries = ['5OF9', '9CDF', '9CDG', '9CDI', '9CDJ', '9CDH']
jobs = []
for pdb in entries:
    jobs += [(f'{pdb}.cif', f'https://files.rcsb.org/download/{pdb}.cif'),
             (f'{pdb}_assembly1.cif', f'https://files.rcsb.org/download/{pdb}-assembly1.cif'),
             (f'{pdb}_entry.json', f'https://data.rcsb.org/rest/v1/core/entry/{pdb}'),
             (f'{pdb}_entity1.json', f'https://data.rcsb.org/rest/v1/core/polymer_entity/{pdb}/1')]
jobs += [('5OF9.pdb', 'https://files.rcsb.org/download/5OF9.pdb'),
         ('Q9Y6X9.fasta', 'https://rest.uniprot.org/uniprotkb/Q9Y6X9.fasta')]
for name, url in jobs:
    path = ROOT / 'raw' / name
    status = 'reused'
    try:
        if not path.exists() or path.stat().st_size == 0:
            with urllib.request.urlopen(url, timeout=45) as response:
                payload = response.read()
            path.write_bytes(payload)
            status = 'downloaded'
        records.append(dict(file='raw/'+name, url=url, status=status,
                            bytes=path.stat().st_size,
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                            retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
        session.logger.info(f'{name}: {status}')
    except Exception as error:
        records.append(dict(file='raw/'+name,url=url,status='failed',error=str(error)))
        session.logger.warning(f'{name}: {error}')
    (ROOT/'logs'/'downloads.json').write_text(json.dumps(records,indent=2)+'\n')
session.logger.info('Reference download pass complete. See logs/downloads.json.')
