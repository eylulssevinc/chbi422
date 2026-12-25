"""Write checksums and create the local reference-v1 release archive."""
from pathlib import Path
import hashlib,json,zipfile,shutil
ROOT=Path(__file__).resolve().parents[1]
def main():
    qa=json.loads((ROOT/'analysis/validation_checks.json').read_text())
    rt=json.loads((ROOT/'analysis/chimerax_roundtrip.json').read_text())
    assert qa['status']=='passed' and all(x['passed'] for x in rt)
    for d in ROOT.rglob('__pycache__'): shutil.rmtree(d)
    files=[]
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file() or path.name in ['manifest.json','CHECKSUMS.sha256']:continue
        data=path.read_bytes();files.append(dict(path=str(path.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    manifest=dict(reference_id='reference-v1',freeze_date='2026-12-17',status='locally_frozen',target='prepared/MORC2_5OF9_B_protein.pdb',chain='B',observed_residue_mask='1-510,519-528,534-551',biological_sequence_range='1-551',observed_residue_count=538,hotspots={'A':'B15,B18,B21,B24','B':'B207,B208,B227'},binder_generation_started=False,numerical_checks_passed=len(qa['checks']),pdb_roundtrip_checks_passed=len(rt),collaborator_review='not_recorded',remote_publication=False,known_coordinate_limits=['no modeled MORC2 after551','no modeled DNA','CW loops not reconstructed'],files=files)
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    checkfiles=files+[dict(path='manifest.json',sha256=hashlib.sha256((ROOT/'manifest.json').read_bytes()).hexdigest())]
    (ROOT/'CHECKSUMS.sha256').write_text(''.join(f'{f["sha256"]}  {f["path"]}\n' for f in checkfiles))
    archive=ROOT.parent/'reference-v1.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for path in sorted(ROOT.rglob('*')):
            if path.is_file():z.write(path,arcname=str(Path(ROOT.name)/path.relative_to(ROOT)))
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    (ROOT.parent/'reference-v1.zip.sha256').write_text(digest+'  reference-v1.zip\n')
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    for f in checkfiles:assert hashlib.sha256((ROOT/f['path']).read_bytes()).hexdigest()==f['sha256']
    print(json.dumps(dict(files=len(files)+2,archive_bytes=archive.stat().st_size,archive_sha256=digest,status='verified'),indent=2))
if __name__=='__main__':main()
