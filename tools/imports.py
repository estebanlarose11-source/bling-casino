# Réglages d'import Godot des nouvelles images : mêmes réglages (compression carte graphique) que celles de la banque.  python3 tools/imports.py
import glob,os
par=lambda f:open(f).read().split('[params]')[1]
D={'n':par('godot/assets/tex/bois_n.webp.import'),'c':par('godot/assets/tex/bois.webp.import'),'lum':par('godot/assets/decor/lum0.webp.import'),'dir':par('godot/assets/decor/dir0.webp.import')}
for f in glob.glob('godot/assets/tex/*.webp')+glob.glob('godot/assets/decor/*_lum.webp')+glob.glob('godot/assets/decor/*_dir.webp'):
    b=os.path.basename(f)[:-5]; k='lum' if b.endswith('_lum') else 'dir' if b.endswith('_dir') else 'n' if b.endswith('_n') else 'c'; q=f+'.import'
    if os.path.exists(q) and par(q)==D[k]: continue
    if os.path.exists(q) and not any(x in b for x in('_lum','_dir','parquet','brique_claire','carrelage','liege','rideau_fer','produits','affiches','tableau_','plan_ville','ens_','ecrans_pixel')): continue
    open(q,'w').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://%s"\n\n[params]%s'%(f[6:],D[k])); print('import',b)
