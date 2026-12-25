"""Save official preprocessing source for a read-only target-input audit.
Run within ChimeraX; this script downloads text, never executes it.
"""
from pathlib import Path
import json,urllib.request,hashlib
ROOT=Path(__file__).resolve().parents[1]
dest=ROOT/'logs/upstream_source_audit';dest.mkdir(exist_ok=True)
sources=[('BindCraft','martinpacesa/BindCraft','functions/colabdesign_utils.py'),('ColabDesign','sokrypton/ColabDesign','colabdesign/af/prep.py')]
records=[]
for label,repo,sourcepath in sources:
    try:
        with urllib.request.urlopen(f'https://api.github.com/repos/{repo}/commits/main',timeout=30) as response: meta=json.load(response)
        sha=meta['sha'];url=f'https://raw.githubusercontent.com/{repo}/{sha}/{sourcepath}'
        with urllib.request.urlopen(url,timeout=30) as response:data=response.read()
        outfile=dest/(label+'_source.txt');outfile.write_bytes(data)
        records.append(dict(repository=repo,commit=sha,path=sourcepath,url=url,local_file=str(outfile.relative_to(ROOT)),sha256=hashlib.sha256(data).hexdigest()))
        session.logger.info(f'Saved {label} source for read-only audit at {sha}.')
    except Exception as error:
        records.append(dict(repository=repo,status='failed',error=str(error)))
(dest/'provenance.json').write_text(json.dumps(records,indent=2)+'\n')
