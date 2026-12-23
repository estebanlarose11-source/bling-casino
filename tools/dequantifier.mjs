// modèles : précision compressée -> nombres normaux (Godot ne lit pas KHR_mesh_quantization)
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dequantize } from '@gltf-transform/functions'; import fs from 'fs';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
for (const d of ['meubles', 'armes']) for (const f of fs.readdirSync('assets/' + d)) { const doc = await io.read(`assets/${d}/${f}`); await doc.transform(dequantize()); doc.getRoot().listExtensionsUsed().filter(e => e.extensionName === 'KHR_mesh_quantization').forEach(e => e.dispose()); await io.write(`godot/assets/${d}/${f}`, doc); }
