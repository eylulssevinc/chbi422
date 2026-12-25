"""Run in the ChimeraX GUI to render inspectable reference figures and sessions."""
from pathlib import Path
import json
from chimerax.core.commands import run
ROOT=Path(__file__).resolve().parents[1]
commands=[]
def cmd(s):
    commands.append(s)
    return run(session,s)
def image(name):
    cmd(f'save "{ROOT}/figures/{name}.png" width 1800 supersample 3')
def openmodel(path):
    return cmd(f'open "{ROOT}/{path}"')[0]
def spec(m):return '#'+m.id_string

try:
    cmd('close all')
    cmd('set bgColor white')
    cmd('camera ortho')
    cmd('lighting soft')
    cmd('graphics silhouettes true')
    d=openmodel('prepared/5OF9_native_dimer_cofactors.pdb'); ds=spec(d)
    cmd(f'hide {ds} atoms');cmd(f'cartoon {ds}')
    cmd(f'color {ds}/A lightgray');cmd(f'color {ds}/B cornflowerblue')
    cmd(f'show {ds}:ANP,MG,ZN atoms');cmd(f'color {ds}:ANP magenta');cmd(f'color {ds}:MG lime');cmd(f'color {ds}:ZN gold')
    cmd(f'show {ds}/B:18 atoms');cmd(f'color {ds}/B:18 orange');cmd(f'label {ds}/B:18 residues')
    cmd('wait 1');cmd(f'view {ds} orient pad 0.12');image('01_native_dimer')
    cmd(f'save "{ROOT}/figures/native_dimer.cxs"')
    m=openmodel('prepared/MORC2_5OF9_B_protein.pdb');ms=spec(m)
    # Same frame, opposite protomer provides a reproducible interface-facing view.
    cmd(f'hide {ds} models');cmd(f'hide {ms} atoms');cmd(f'hide {ms} cartoons');cmd(f'surface {ms}')
    cmd(f'color {ms} lightgray')
    cmd(f'color {ms}/B:15,18,21,24 orange');cmd(f'color {ms}/B:207,208,227 purple')
    cmd(f'view {ms} zalign {ds}/A infrontof {ms}/B pad 0.12');image('02_monomer_patches')
    for name,rs in [('A','15,18,21,24'),('B','207,208,227')]:
        cmd(f'show {ms}/B:{rs} atoms');cmd(f'style {ms}/B:{rs} stick')
        for n in rs.split(','):
            offset='-3,2,2' if n=='207' else ('2,-2,2' if n=='208' else '0,0,2')
            cmd(f'label {ms}/B:{n} residues offset {offset}')
        cmd(f'view {ms}/B:{rs} pad 0.35')
        image(f'03_patch_{name}_close')
        cmd(f'label delete {ms}/B:{rs}')
        cmd(f'hide {ms}/B:{rs} atoms')
    cmd(f'view {ms} zalign {ds}/A infrontof {ms}/B')
    cmd(f'save "{ROOT}/figures/monomer_patches.cxs"')
    cmd(f'hide {ms} surfaces');cmd(f'cartoon {ms}');cmd(f'show {ms} cartoons');cmd(f'color {ms} cornflowerblue')
    contexts=[]
    for pid,col in [('9CDF','orange'),('9CDG','purple'),('9CDI','forestgreen'),('9CDJ','salmon')]:
        c=openmodel(f'context/{pid}_aligned_B_to_5OF9_B.pdb');cs=spec(c);contexts.append(c)
        cmd(f'hide {cs} atoms');cmd(f'cartoon {cs}/B');cmd(f'show {cs}/B cartoons');cmd(f'hide {cs}/A cartoons');cmd(f'color {cs} {col}')
    cmd('wait 1')
    cmd('view #2-6/B orient pad 0.12')
    image('04_context_overlay')
    cmd(f'save "{ROOT}/figures/context_overlay.cxs"')
    for c in contexts:cmd(f'hide {spec(c)} models')
    cmd(f'hide {ms} cartoons');cmd(f'show {ms} surfaces')
    cmd(f'color {ms} lightgray');cmd(f'color {ms}/B:510,519,528,534,551 red')
    cmd(f'color {ms}/B:15,18,21,24 orange');cmd(f'color {ms}/B:207,208,227 purple')
    cmd(f'view {ms} orient');image('05_missing_region_endpoints')
    cmd(f'view {ms} zalign {ds}/A infrontof {ms}/B')
    cmd(f'color {ms}/B:510,519,528,534,551 lightgray')
    cmd(f'save "{ROOT}/figures/reference_v1_inspection.cxs"')
    (ROOT/'logs/render_status.json').write_text(json.dumps(dict(status='completed',figures=len(list((ROOT/'figures').glob('*.png')))),indent=2)+'\n')
except Exception as error:
    (ROOT/'logs/render_status.json').write_text(json.dumps(dict(status='failed',error=str(error)),indent=2)+'\n')
    raise
finally:
    (ROOT/'scripts/render_commands.cxc').write_text('\n'.join(commands)+'\n')
    cmd(f'log save "{ROOT}/logs/chimerax_render_log.html"')
