"""Independent round-trip through the ChimeraX PDB reader, run in GUI."""
from pathlib import Path
import json
from chimerax.core.commands import run
ROOT=Path(__file__).resolve().parents[1]
results=[]
for filename,chains,nres,natoms in [
    ('MORC2_5OF9_B_protein.pdb',['B'],538,4357),
    ('MORC2_5OF9_B_cofactors.pdb',['B'],541,4390),
    ('5OF9_native_dimer_protein.pdb',['A','B'],1074,8700),
    ('5OF9_native_dimer_cofactors.pdb',['A','B'],1080,8766)]:
    models=run(session,f'open "{ROOT}/prepared/{filename}"')
    m=models[0]
    got=dict(file=filename,chains=sorted(c.chain_id for c in m.chains),residues=m.num_residues,atoms=m.num_atoms,chain_sequences={c.chain_id:len(c.characters) for c in m.chains})
    got['passed']=got['chains']==chains and got['residues']==nres and got['atoms']==natoms
    results.append(got)
    run(session,f'close #{m.id_string}')
(ROOT/'analysis/chimerax_roundtrip.json').write_text(json.dumps(results,indent=2)+'\n')
assert all(r['passed'] for r in results),results
session.logger.info('All four prepared coordinate files passed ChimeraX round-trip checks.')
