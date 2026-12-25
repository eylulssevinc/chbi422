"""Prepare and measure the MORC2 reference without generating binders.

Run with the Python bundled with ChimeraX 1.12. No network required.
All distances are Angstrom; all areas are Angstrom squared.
"""
from pathlib import Path
from collections import defaultdict, Counter
import csv, json, hashlib, platform
import numpy as np
from scipy.spatial.distance import cdist
from chimerax.mmcif import get_mmcif_tables
from chimerax.surface import spheres_surface_area

ROOT = Path(__file__).resolve().parents[1]
IDS = ['5OF9','9CDF','9CDG','9CDI','9CDJ','9CDH']
AA = dict(zip('ALA ARG ASN ASP CYS GLN GLU GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL'.split(), 'ARNDCQEGHILKMFPSTWYV'))
SIDE = dict(zip(AA, ['CB','CB CG CD NE CZ NH1 NH2','CB CG OD1 ND2','CB CG OD1 OD2','CB SG','CB CG CD OE1 NE2','CB CG CD OE1 OE2','','CB CG ND1 CD2 CE1 NE2','CB CG1 CG2 CD1','CB CG CD1 CD2','CB CG CD CE NZ','CB CG SD CE','CB CG CD1 CD2 CE1 CE2 CZ','CB CG CD','CB OG','CB OG1 CG2','CB CG CD1 CD2 NE1 CE2 CE3 CZ2 CZ3 CH2','CB CG CD1 CD2 CE1 CE2 CZ OH','CB CG1 CG2']))
RADII = {'C':1.70,'N':1.55,'O':1.52,'S':1.80,'P':1.80,'MG':1.73,'ZN':1.39}

def table(path, category, fields):
    ts = get_mmcif_tables(str(path), [category])
    return [dict(zip(fields,row)) for row in ts[0].fields(fields)] if ts else []

def writecsv(path, rows, fields=None):
    rows = list(rows)
    with (ROOT/path).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]))
        w.writeheader(); w.writerows(rows)

def atomkey(a): return a['chain'],a['resi'],a['icode']

def load(path):
    ff=['group_PDB','id','type_symbol','label_atom_id','label_alt_id','label_comp_id','label_asym_id','label_seq_id','pdbx_PDB_ins_code','Cartn_x','Cartn_y','Cartn_z','occupancy','B_iso_or_equiv','auth_seq_id','auth_asym_id','pdbx_PDB_model_num']
    raw=table(path,'atom_site',ff)
    options=defaultdict(list)
    for row in raw:
        if row['pdbx_PDB_model_num']!='1' or row['type_symbol'].upper() in ('H','D'): continue
        a=dict(group=row['group_PDB'],element=row['type_symbol'].upper(),name=row['label_atom_id'],alt='' if row['label_alt_id'] in ('.','?') else row['label_alt_id'],resname=row['label_comp_id'],label_chain=row['label_asym_id'],seq_id=row['label_seq_id'],icode='' if row['pdbx_PDB_ins_code'] in ('.','?') else row['pdbx_PDB_ins_code'],xyz=np.array([float(row[k]) for k in ['Cartn_x','Cartn_y','Cartn_z']]),occupancy=float(row['occupancy']),bfactor=float(row['B_iso_or_equiv']),resi=int(row['auth_seq_id']),chain=row['auth_asym_id'])
        options[atomkey(a)].append(a)
    atoms=[]; alternates=[]
    for key,rs in options.items():
        altset=sorted(set(a['alt'] for a in rs if a['alt']))
        chosen=max(altset,key=lambda alt:(np.mean([a['occupancy'] for a in rs if a['alt']==alt]),alt=='A')) if altset else ''
        if altset: alternates.append(dict(chain=key[0],resi=key[1],icode=key[2],resname=rs[0]['resname'],chosen_alt=chosen,alternatives=';'.join(altset),reason='highest mean occupancy; A wins ties'))
        byname={}
        for a in rs:
            if a['occupancy']<=0 or a['alt'] not in ('',chosen): continue
            if a['name'] not in byname or a['occupancy']>byname[a['name']]['occupancy']: byname[a['name']]=a
        atoms.extend(byname.values())
    return atoms,alternates

def protein(atoms, chain=None): return [a for a in atoms if a['group']=='ATOM' and a['resname'] in AA and (chain is None or a['chain']==chain)]
def coords(atoms): return np.array([a['xyz'] for a in atoms],dtype=np.float64).reshape((-1,3))
def residues(atoms):
    out=defaultdict(list)
    for a in atoms: out[atomkey(a)].append(a)
    return out

def pdb(path, atoms, remarks=(), transform=None):
    lines=['HEADER    MORC2 REFERENCE-V1']+['REMARK 900 '+r for r in remarks]
    if '5OF9' in str(path) and 'aligned' not in str(path):
        canonical=''.join(x.strip() for x in (ROOT/'raw/Q9Y6X9.fasta').read_text().splitlines() if not x.startswith('>'))
        reverse={v:k for k,v in AA.items()}
        for ch in sorted(set(a['chain'] for a in protein(atoms))):
            names=[reverse[x] for x in canonical[:551]]
            for i in range(0,len(names),13):
                lines.append(f'SEQRES {i//13+1:3d} {ch} {len(names):4d}  '+ ' '.join(names[i:i+13]))
    last=None; serial=1
    for a in atoms:
        if last is not None and a['chain']!=last: lines.append(f'TER   {serial:5d}'); serial+=1
        xyz=a['xyz'] if transform is None else a['xyz']@transform[0]+transform[1]
        name=a['name']
        atomname=(f' {name:<3}' if len(a['element'])==1 and len(name)<4 else f'{name:<4}')
        lines.append(f"{a['group']:<6}{serial:5d} {atomname} {a['resname']:>3} {a['chain']:1}{a['resi']:4d}{a['icode']:1}   {xyz[0]:8.3f}{xyz[1]:8.3f}{xyz[2]:8.3f}{a['occupancy']:6.2f}{a['bfactor']:6.2f}          {a['element']:>2}  ")
        serial+=1; last=a['chain']
    lines+=['TER','END']
    (ROOT/path).write_text('\n'.join(lines)+'\n')

def sasa(atoms):
    return spheres_surface_area(coords(atoms),np.array([RADII[a['element']]+1.4 for a in atoms],dtype=np.float64))

def ranges(numbers):
    groups=[]
    for n in sorted(set(numbers)):
        if groups and n==groups[-1][-1]+1: groups[-1].append(n)
        else: groups.append([n])
    return ','.join(str(g[0]) if len(g)==1 else f'{g[0]}-{g[-1]}' for g in groups)

def kabsch(mobile,reference):
    mc=mobile.mean(0); rc=reference.mean(0)
    u,s,vt=np.linalg.svd((mobile-mc).T@(reference-rc))
    fix=np.eye(3); fix[2,2]=np.linalg.det(u@vt)
    rot=u@fix@vt; trans=rc-mc@rot
    return rot,trans

def fit_chain(atoms, ref, chain):
    ca={a['resi']:a['xyz'] for a in protein(atoms,chain) if a['name']=='CA'}
    cr={a['resi']:a['xyz'] for a in ref if a['name']=='CA'}
    # GHKL core; deliberately omit the ATP lid, interface N terminus and mobile CC1.
    ns=sorted(set(ca)&set(cr)&set(list(range(30,80))+list(range(110,251))))
    mob=np.array([ca[n] for n in ns]); dst=np.array([cr[n] for n in ns])
    keep=np.ones(len(ns),dtype=bool)
    for _ in range(5):
        rot,trans=kabsch(mob[keep],dst[keep]); dist=np.linalg.norm(mob@rot+trans-dst,axis=1)
        new=dist<=2.0
        if np.array_equal(new,keep) or new.sum()<50: break
        keep=new
    rot,trans=kabsch(mob[keep],dst[keep]); dist=np.linalg.norm(mob@rot+trans-dst,axis=1)
    return (rot,trans),dict(core_ca_available=len(ns),core_ca_fitted=int(keep.sum()),core_residues_fitted=[n for n,k in zip(ns,keep) if k],core_rmsd_A=float(np.sqrt(np.mean(dist[keep]**2))),core_all_ca_rmsd_A=float(np.sqrt(np.mean(dist**2))))

def main():
    canonical=''.join(x.strip() for x in (ROOT/'raw/Q9Y6X9.fasta').read_text().splitlines() if not x.startswith('>'))
    (ROOT/'prepared/MORC2_canonical_Q9Y6X9.fasta').write_text('>MORC2_HUMAN_Q9Y6X9_canonical\n'+canonical+'\n')
    sources={}; maps=[]; missing=[]; summaries=[]; mutations=[]; alternatives=[]; assembly_checks=[]
    for pid in IDS:
        path=ROOT/'raw'/f'{pid}.cif'; aa,alt=load(path); sources[pid]=aa
        alternatives += [dict(pdb_id=pid,**r) for r in alt]
        scheme=table(path,'pdbx_poly_seq_scheme',['asym_id','entity_id','seq_id','mon_id','pdb_seq_num','pdb_strand_id','pdb_ins_code'])
        refs=table(path,'struct_ref_seq',['pdbx_strand_id','seq_align_beg','seq_align_end','db_align_beg','db_align_end'])
        refdict={r['pdbx_strand_id']:r for r in refs}
        # The independently downloaded assembly is inspected, not assumed identical.
        assm,unused=load(ROOT/'raw'/f'{pid}_assembly1.cif')
        pp=protein(aa); pa=protein(assm)
        maxdelta=float(np.max(np.abs(coords(pp)-coords(pa)))) if len(pp)==len(pa) else None
        assembly_checks.append(dict(pdb_id=pid,asymmetric_unit_protein_atoms=len(pp),assembly1_protein_atoms=len(pa),max_coordinate_difference_A=maxdelta,assembly_generation=table(path,'pdbx_struct_assembly_gen',['assembly_id','oper_expression','asym_id_list'])))
        allres=residues(pp)
        for ch in sorted(set(a['chain'] for a in pp)):
            rr={k:v for k,v in allres.items() if k[0]==ch}; seqindex={k:i+1 for i,k in enumerate(rr)}
            chainrows=[r for r in scheme if r['pdb_strand_id']==ch and r['mon_id'] in AA]
            absent=[]; mismatch=[]
            for r in chainrows:
                n=int(r['pdb_seq_num']); ins='' if r['pdb_ins_code'] in ('.','?') else r['pdb_ins_code']; key=(ch,n,ins)
                sr=refdict.get(ch); idx=int(r['seq_id']); cp=''
                if sr and int(sr['seq_align_beg'])<=idx<=int(sr['seq_align_end']): cp=idx-int(sr['seq_align_beg'])+int(sr['db_align_beg'])
                present=key in rr
                status='observed' if present else ('unobserved_native' if cp else 'unobserved_expression_tag')
                if cp and AA[r['mon_id']]!=canonical[cp-1]: mismatch.append(f'{canonical[cp-1]}{cp}{AA[r["mon_id"]]}')
                target=pid=='5OF9' and ch=='B' and present
                maps.append(dict(pdb_id=pid,auth_chain=ch,auth_resi=n,insertion_code=ins,label_chain=r['asym_id'],label_seq_id=idx,residue_name=r['mon_id'],canonical_resi=cp,canonical_aa=canonical[cp-1] if cp else '',coordinate_status=status,prepared_chain='B' if target else '',prepared_resi=n if target else '',input_sequence_index=seqindex[key] if target else ''))
                if cp and not present: absent.append(cp)
            for group in ranges(absent).split(','):
                if group: missing.append(dict(pdb_id=pid,auth_chain=ch,canonical_range=group,status='unobserved',action='not rebuilt; no coordinates invented'))
            summaries.append(dict(pdb_id=pid,chain=ch,declared_native_range=f'{refs[0]["db_align_beg"]}-{refs[0]["db_align_end"]}' if refs else '',deposited_polymer_positions=len(chainrows),observed_residues=len(rr),observed_ranges=ranges(k[1] for k in rr),missing_native_ranges=ranges(absent),sequence_differences=';'.join(mismatch)))
        dif=table(path,'struct_ref_seq_dif',['pdbx_pdb_strand_id','seq_num','mon_id','db_mon_id','details'])
        mutations += [dict(pdb_id=pid,**r) for r in dif]
    writecsv('maps/residue_map_all_structures.csv',maps)
    writecsv('maps/residue_map_5OF9.csv',[r for r in maps if r['pdb_id']=='5OF9'])
    writecsv('maps/missing_residues.csv',missing)
    writecsv('maps/construct_summary.csv',summaries)
    writecsv('maps/sequence_discrepancies.csv',mutations)
    writecsv('maps/alternate_conformations.csv',alternatives)
    (ROOT/'analysis/assembly_checks.json').write_text(json.dumps(assembly_checks,indent=2)+'\n')

    atoms=sources['5OF9']; A=protein(atoms,'A'); B=protein(atoms,'B'); AB=A+B
    co=[a for a in atoms if a['resname'] in ('ANP','MG','ZN')]
    remark=['SOURCE 5OF9; WT HUMAN MORC2; AUTHOR NUMBERING RETAINED.',
            'HEAVY ATOMS ONLY; NO MINIMIZATION OR LOOP RECONSTRUCTION.',
            'B MISSING RESIDUES 511-518,529-533,552-603; NEVER CLOSE GAPS.',
            'B OBSERVED MASK 1-510,519-528,534-551; 538 RESIDUES.',
            'REFERENCE-V1; COORDINATES RETAIN ORIGINAL 5OF9 FRAME.']
    pdb('prepared/MORC2_5OF9_B_protein.pdb',B,remark)
    pdb('prepared/MORC2_5OF9_B_cofactors.pdb',B+[a for a in co if a['chain']=='B'],remark)
    pdb('prepared/5OF9_native_dimer_protein.pdb',AB,remark)
    pdb('prepared/5OF9_native_dimer_cofactors.pdb',A+[a for a in co if a['chain']=='A']+B+[a for a in co if a['chain']=='B'],remark)
    seq=''.join(AA[r[0]['resname']] for r in residues(B).values())
    (ROOT/'prepared/MORC2_5OF9_B_observed.fasta').write_text('>5OF9_B_observed_538_positions_gap_omitting_model_input_NOT_expression_construct\n'+seq+'\n')
    (ROOT/'prepared/MORC2_WT_1-551_biological.fasta').write_text('>MORC2_WT_1-551_biological_sequence_includes_unresolved_loops\n'+canonical[:551]+'\n')
    retained=[dict(auth_chain=k[0],auth_resi=k[1],insertion_code=k[2],residue_name=rs[0]['resname']) for k,rs in residues(B).items()]
    writecsv('maps/retained_residue_mask.csv',retained)
    quality=[]; backbone=[]
    for k,rs in residues(AB).items():
        expected=set('N CA C O'.split()+SIDE[rs[0]['resname']].split()); actual={a['name'] for a in rs}
        quality.append(dict(chain=k[0],resi=k[1],resname=rs[0]['resname'],missing_heavy_atoms=';'.join(sorted(expected-actual)),mean_B_A2=np.mean([a['bfactor'] for a in rs]),min_occupancy=min(a['occupancy'] for a in rs)))
    for chain in [A,B]:
        rr=list(residues(chain).items())
        for (k,rs),(k2,rs2) in zip(rr,rr[1:]):
            ca={a['name']:a for a in rs}; cb={a['name']:a for a in rs2}
            d=float(np.linalg.norm(ca['C']['xyz']-cb['N']['xyz']))
            if k2[1]!=k[1]+1 or d>2.0: backbone.append(dict(chain=k[0],left_resi=k[1],right_resi=k2[1],C_to_N_A=d,reason='numbering_gap' if k2[1]!=k[1]+1 else 'long_backbone_bond'))
    writecsv('analysis/residue_quality.csv',quality)
    writecsv('analysis/backbone_discontinuities.csv',backbone)
    writecsv('maps/cofactor_inventory.csv',[dict(chain=k[0],resi=k[1],resname=rs[0]['resname'],heavy_atom_count=len(rs),centroid_x=coords(rs).mean(0)[0],centroid_y=coords(rs).mean(0)[1],centroid_z=coords(rs).mean(0)[2]) for k,rs in residues(co).items()])
    areaA=sasa(A); areaB=sasa(B); areaAB=sasa(AB); areaBC=sasa(B+[a for a in co if a['chain']=='B'])[:len(B)]
    d=cdist(coords(A),coords(B)); ii,jj=np.where(d<=5.0)
    pairrows=[]; grouped=defaultdict(list)
    for i,j in zip(ii,jj): grouped[(atomkey(A[i]),atomkey(B[j]))].append((float(d[i,j]),i,j))
    for (ka,kb),hits in sorted(grouped.items()):
        dist,i,j=min(hits)
        pairrows.append(dict(chain_A='A',resi_A=ka[1],resname_A=A[i]['resname'],chain_B='B',resi_B=kb[1],resname_B=B[j]['resname'],minimum_distance_A=dist,closest_atom_A=A[i]['name'],closest_atom_B=B[j]['name'],heavy_atom_pairs_within_5A=len(hits)))
    writecsv('analysis/native_residue_contacts_5A.csv',pairrows)
    candidate=[]; minco=cdist(coords(B),coords([a for a in co if a['chain']=='B'])); yc=coords([a for a in B if a['resi']==18]); gapcoords=coords([a for a in B if a['resi'] in [1,510,519,528,534,551]])
    for chain,ar,arc in [(A,areaA,areaAB[:len(A)]),(B,areaB,areaAB[len(A):])]:
        for k,rs in residues(chain).items():
            inds=[i for i,a in enumerate(chain) if atomkey(a)==k]
            if k[0]!='B': continue
            sc=[i for i in inds if chain[i]['name'] not in ('N','CA','C','O','OXT')]
            cr=[r for r in pairrows if r['resi_B']==k[1]]
            anpcoords=coords([a for a in co if a['chain']=='B' and a['resname']=='ANP'])
            candidate.append(dict(chain='B',resi=k[1],resname=rs[0]['resname'],monomer_sasa_A2=float(ar[inds].sum()),dimer_sasa_A2=float(arc[inds].sum()),buried_by_partner_A2=float((ar[inds]-arc[inds]).sum()),sidechain_monomer_sasa_A2=float(ar[sc].sum()),cofactor_monomer_sasa_A2=float(areaBC[inds].sum()),nearest_partner_A=float(d[:,inds].min()),partner_contact_residues=';'.join(str(r['resi_A']) for r in cr),min_ANP_distance_A=float(cdist(coords(rs),anpcoords).min()),min_Y18_distance_A=float(cdist(coords(rs),yc).min()),min_gap_endpoint_distance_A=float(cdist(coords(rs),gapcoords).min()),mean_B_A2=float(np.mean([a['bfactor'] for a in rs])),missing_heavy_atoms=';'.join(sorted(set('N CA C O'.split()+SIDE[rs[0]['resname']].split())-{a['name'] for a in rs}))))
    writecsv('analysis/target_residue_metrics.csv',candidate)
    summary=dict(target_chain='B',target_observed_residues=len(retained),target_heavy_atoms=len(B),native_residue_contact_pairs_5A=len(pairrows),native_contact_residues_A=len(set(r['resi_A'] for r in pairrows)),native_contact_residues_B=len(set(r['resi_B'] for r in pairrows)),sasa_A_A2=float(areaA.sum()),sasa_B_A2=float(areaB.sum()),sasa_AB_A2=float(areaAB.sum()),total_delta_sasa_A2=float(areaA.sum()+areaB.sum()-areaAB.sum()),half_total_delta_sasa_A2=float((areaA.sum()+areaB.sum()-areaAB.sum())/2),B_burial_A2=float(areaB.sum()-areaAB[len(A):].sum()),sasa_method='ChimeraX analytic spheres_surface_area; Bondi heavy-atom radii C1.70 N1.55 O1.52 S1.80; probe1.40A; protein-only main comparison',canonical_sequence_length=len(canonical),missing_heavy_atom_residues=[q for q in quality if q['missing_heavy_atoms']])
    (ROOT/'analysis/native_interface_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    # Context: align each assembly in turn to B; retain the entire assembly transform.
    contextrows=[]; fitrows=[]
    for pid in IDS[1:]:
        aa=sources[pid]
        for ch in ['A','B']:
            xf,fit=fit_chain(aa,B,ch); fitrows.append(dict(pdb_id=pid,aligned_chain=ch,**fit,rotation_row_vectors=xf[0].tolist(),translation=xf[1].tolist()))
            pdb(f'context/{pid}_aligned_{ch}_to_5OF9_B.pdb',aa,[f'SOURCE {pid}; FIT CHAIN {ch} GHKL CORE TO WT 5OF9 B.','REFERENCE-V1 CONTEXT ONLY; CONSTRUCT AND MUTATIONS IN MAPS.'],xf)
            refca={a['resi']:a['xyz'] for a in B if a['name']=='CA'}
            aligned={a['resi']:a['xyz']@xf[0]+xf[1] for a in protein(aa,ch) if a['name']=='CA'}
            for n in sorted(set(refca)&set(aligned)):
                contextrows.append(dict(pdb_id=pid,aligned_chain=ch,canonical_resi=n,CA_displacement_A=float(np.linalg.norm(refca[n]-aligned[n]))))
    writecsv('analysis/context_local_displacements.csv',contextrows)
    (ROOT/'analysis/context_fits.json').write_text(json.dumps(fitrows,indent=2)+'\n')
    (ROOT/'logs/software.json').write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,chimerax='1.12 (2026-06-12)',platform=platform.platform(),script='scripts/prepare_reference.py'),indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
