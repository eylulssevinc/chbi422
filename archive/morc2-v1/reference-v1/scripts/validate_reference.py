"""Numerical validation and positive/negative geometry controls; no predictions."""
import csv,json,copy
import numpy as np
from scipy.spatial import cKDTree
import prepare_reference as p
ROOT=p.ROOT

def read_pdb(path):
    atoms=[]
    for line in path.read_text().splitlines():
        if line[:6].strip() not in ('ATOM','HETATM'): continue
        atoms.append(dict(group=line[:6].strip(),name=line[12:16].strip(),resname=line[17:20].strip(),chain=line[21],resi=int(line[22:26]),icode=line[26].strip(),xyz=np.array([float(line[30:38]),float(line[38:46]),float(line[46:54])]),element=line[76:78].strip()))
    return atoms

def main():
    checks=[]
    def check(name,passed,detail):
        checks.append(dict(check=name,passed=bool(passed),detail=detail))
        if not passed: raise AssertionError(name+': '+str(detail))
    src=p.load(ROOT/'raw/5OF9.cif')[0]; A=p.protein(src,'A'); B=p.protein(src,'B')
    out=read_pdb(ROOT/'prepared/MORC2_5OF9_B_protein.pdb')
    check('target residue count',len(p.residues(out))==538,len(p.residues(out)))
    check('only B protein heavy atoms',len(out)==4357 and all(a['chain']=='B' and a['group']=='ATOM' and a['element'] not in ['H','D'] for a in out),len(out))
    check('author numbering and input atom order',[(p.atomkey(a),a['name']) for a in out]==[(p.atomkey(a),a['name']) for a in B],'compared every retained atom')
    delta=float(np.max(np.abs(p.coords(B)-p.coords(out))))
    check('source coordinate frame preserved',delta<1e-8,dict(max_coordinate_difference_A=delta))
    expected=set(range(1,511))|set(range(519,529))|set(range(534,552))
    check('exact residue mask',set(a['resi'] for a in out)==expected,'1-510,519-528,534-551')
    cof=read_pdb(ROOT/'prepared/MORC2_5OF9_B_cofactors.pdb')
    nonprotein=[a for a in cof if a['group']=='HETATM']
    check('cofactor identities',sorted(set((a['resi'],a['resname']) for a in nonprotein))==[(701,'ZN'),(702,'ANP'),(703,'MG')],dict(atoms=len(nonprotein)))
    check('cofactor file protein matches input',np.max(np.abs(p.coords([a for a in cof if a['group']=='ATOM'])-p.coords(out)))<1e-8,'all 4357 protein heavy atoms identical')
    native=read_pdb(ROOT/'prepared/5OF9_native_dimer_protein.pdb')
    check('native dimer frame matches target',np.max(np.abs(p.coords(p.protein(native,'B'))-p.coords(out)))<1e-8,'chain B exact match')
    q=list(csv.DictReader((ROOT/'analysis/residue_quality.csv').open()))
    check('complete source heavy atoms',all(not r['missing_heavy_atoms'] for r in q),'standard amino acid heavy-atom inventories')
    mapped=list(csv.DictReader((ROOT/'maps/residue_map_5OF9.csv').open()))
    targetmap=[r for r in mapped if r['prepared_chain']=='B']
    check('complete unique sequence map',len(targetmap)==538 and {int(r['input_sequence_index']) for r in targetmap}==set(range(1,539)),'538 source-to-input correspondences')
    from define_patches import PATCHES
    for pid,patch in PATCHES.items():
        for n in patch['residues']:
            r=next(r for r in targetmap if int(r['prepared_resi'])==n)
            check(f'patch {pid} residue B{n} correspondence',int(r['canonical_resi'])==n and int(r['input_sequence_index'])==n,r['residue_name'])
    # Independent neighbour search reproduces residue-pair contact count.
    tree=cKDTree(p.coords(A)); hits=tree.query_ball_point(p.coords(B),5)
    pairs={(A[i]['resi'],B[j]['resi']) for j,idxs in enumerate(hits) for i in idxs}
    recorded=list(csv.DictReader((ROOT/'analysis/native_residue_contacts_5A.csv').open()))
    check('independent contact search',pairs=={(int(r['resi_A']),int(r['resi_B'])) for r in recorded},dict(native_residue_pairs=len(pairs)))
    # A widely separated native partner must have no contacts or buried area.
    translated=[dict(a,xyz=a['xyz']+np.array([1000.,0,0])) for a in A]
    minimum=float(p.cdist(p.coords(translated),p.coords(B)).min())
    bsa=float(p.sasa(translated).sum()+p.sasa(B).sum()-p.sasa(translated+B).sum())
    check('translated noncontacting control',minimum>5 and abs(bsa)<0.01,dict(min_distance_A=minimum,total_delta_sasa_A2=bsa))
    # Self-fit verifies rotation convention used for all full-assembly overlays.
    xf,fit=p.fit_chain(B,B,'B')
    check('self alignment',fit['core_rmsd_A']<1e-8,fit['core_rmsd_A'])
    render=json.loads((ROOT/'logs/render_status.json').read_text())
    check('ChimeraX rendering completed',render['status']=='completed' and render['figures']>=6,render)
    (ROOT/'analysis/validation_checks.json').write_text(json.dumps(dict(status='passed',checks=checks),indent=2)+'\n')
    print(f'{len(checks)} validation checks passed.')

if __name__=='__main__':main()
