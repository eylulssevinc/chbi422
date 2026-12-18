"""Freeze coordinate-supported candidate patches and measure context sensitivity.
Run after prepare_reference.py with ChimeraX's Python.
"""
import json, csv
import numpy as np
from scipy.spatial.distance import cdist
import prepare_reference as p

ROOT=p.ROOT
PATCHES={
    'A':dict(name='Y18-centred',residues=[15,18,21,24],rationale='Experiment-supported Y18 landmark with adjacent exposed threonine side chains on the native footprint; avoids making the nucleotide pocket the target.'),
    'B':dict(name='D208-centred adjacent interface',residues=[207,208,227],rationale='Compact exposed M207/D208/E227 patch on the native partner footprint. D208 contacts the partner CC1 base; offers a spatially distinct approach farther from ANP.')
}

def main():
    aa=p.load(ROOT/'raw/5OF9.cif')[0]; B=p.protein(aa,'B'); A=p.protein(aa,'A'); rr=p.residues(B)
    metrics={int(r['resi']):r for r in csv.DictReader((ROOT/'analysis/target_residue_metrics.csv').open())}
    fitinfo=json.loads((ROOT/'analysis/context_fits.json').read_text())
    rows=[]; geometry=[]; contexts=[]; exclusions=[]
    for patchid,patch in PATCHES.items():
        cb=np.array([next(a['xyz'] for a in rr[('B',n,'')] if a['name']=='CB') for n in patch['residues']])
        geometry.append(dict(patch=patchid,hotspot_string=','.join('B'+str(n) for n in patch['residues']),CB_maximum_span_A=float(cdist(cb,cb).max()),native_burial_sum_A2=sum(float(metrics[n]['buried_by_partner_A2']) for n in patch['residues']),monomer_sasa_sum_A2=sum(float(metrics[n]['monomer_sasa_A2']) for n in patch['residues']),minimum_ANP_distance_A=min(float(metrics[n]['min_ANP_distance_A']) for n in patch['residues']),rationale=patch['rationale']))
        for n in patch['residues']:
            r=metrics[n]
            assert float(r['nearest_partner_A'])<=5 and float(r['sidechain_monomer_sasa_A2'])>20 and not r['missing_heavy_atoms']
            rows.append(dict(patch=patchid,patch_name=patch['name'],chain='B',prepared_residue=n,canonical_residue=n,residue_name=r['resname'],input_sequence_index=n,**{k:r[k] for k in ['monomer_sasa_A2','sidechain_monomer_sasa_A2','buried_by_partner_A2','nearest_partner_A','partner_contact_residues','min_ANP_distance_A','mean_B_A2']}))
        fragment=dict(starting_pdb='prepared/MORC2_5OF9_B_protein.pdb',chains='B',target_hotspot_residues=','.join('B'+str(n) for n in patch['residues']))
        (ROOT/'configs'/f'patch_{patchid}_target_fragment.json').write_text(json.dumps(fragment,indent=2)+'\n')
    p.writecsv('maps/hotspots.csv',rows)
    (ROOT/'analysis/patch_geometry.json').write_text(json.dumps(geometry,indent=2)+'\n')
    # Calculate each patch in each actual deposited conformation, including cofactors.
    for pid in p.IDS:
        atoms=p.load(ROOT/'raw'/f'{pid}.cif')[0]
        for ch in ['A','B']:
            mono=p.protein(atoms,ch); other=p.protein(atoms,'B' if ch=='A' else 'A')
            ownco=[a for a in atoms if a['chain']==ch and a['group']=='HETATM' and a['resname']!='HOH']
            allco=[a for a in atoms if a['group']=='HETATM' and a['resname']!='HOH']
            am=p.sasa(mono); amc=p.sasa(mono+ownco)[:len(mono)]; ad=p.sasa(mono+other+allco)[:len(mono)]
            xf,fit=p.fit_chain(atoms,B,ch)
            for patchid,patch in PATCHES.items():
                inds=[i for i,a in enumerate(mono) if a['resi'] in patch['residues']]
                ns=sorted(set(mono[i]['resi'] for i in inds))
                refca={a['resi']:a['xyz'] for a in B if a['name']=='CA' and a['resi'] in ns}
                mobca={a['resi']:a['xyz']@xf[0]+xf[1] for a in mono if a['name']=='CA' and a['resi'] in ns}
                rms=float(np.sqrt(np.mean([np.linalg.norm(refca[n]-mobca[n])**2 for n in ns])))
                nucleotides=[a for a in ownco if a['resname'] in ['ANP','ATP','ADP']]
                minnu=float(cdist(p.coords([mono[i] for i in inds]),p.coords(nucleotides)).min()) if nucleotides else ''
                contexts.append(dict(pdb_id=pid,aligned_chain=ch,patch=patchid,present_residues=';'.join(map(str,ns)),expected_residue_count=len(patch['residues']),observed_residue_count=len(ns),monomer_patch_sasa_A2=float(am[inds].sum()),cofactor_monomer_patch_sasa_A2=float(amc[inds].sum()),closed_assembly_patch_sasa_A2=float(ad[inds].sum()),buried_by_partner_and_its_cofactors_A2=float(amc[inds].sum()-ad[inds].sum()),patch_CA_rmsd_to_5OF9_B_A=rms,core_fit_rmsd_A=fit['core_rmsd_A'],minimum_nucleotide_distance_A=minnu,nucleotide=';'.join(sorted(set(a['resname'] for a in nucleotides))),modeled_DNA_atoms=sum(a['group']=='ATOM' and a['resname'] not in p.AA for a in atoms),modeled_protein_residues_above_551=len(set(p.atomkey(a) for a in p.protein(atoms) if a['resi']>551)),interpretation='local interface comparison only; no coordinates for CTD or DNA'))
    p.writecsv('analysis/patch_context_accessibility.csv',contexts)
    co=[a for a in aa if a['chain']=='B' and a['resname'] in ('ANP','MG','ZN')]
    gapends=p.coords([a for a in B if a['resi'] in [510,519,528,534,551]])
    for k,rs in rr.items():
        reasons=[]
        if k[1]<=4: reasons.append('mobile native N terminus; missing in reference chain A')
        if cdist(p.coords(rs),gapends).min()<=8: reasons.append('within 8A of unresolved loop/cropped C-terminal endpoint')
        if cdist(p.coords(rs),p.coords(co)).min()<=4: reasons.append('cofactor coordination/pocket neighbourhood; protect ligand volume')
        if reasons: exclusions.append(dict(chain='B',resi=k[1],resname=rs[0]['resname'],reason=';'.join(reasons),interpretation='evaluation mask; not an unsupported BindCraft JSON parameter'))
    p.writecsv('maps/caution_regions.csv',exclusions)
    print(json.dumps(geometry,indent=2))

if __name__=='__main__': main()
