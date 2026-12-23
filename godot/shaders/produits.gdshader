shader_type spatial;
// Boîtes et paquets des rayons : une case de la planche 8 × 8 par boîte (INSTANCE_CUSTOM.x), dessin sur la face, bord étiré sur les côtés.
uniform sampler2D planche : source_color, filter_linear_mipmap_anisotropic;
varying flat vec2 t;
void vertex() {
	float i = floor(INSTANCE_CUSTOM.x + 0.5); t = vec2(mod(i, 8.0), floor(i / 8.0));
	vec3 n = abs(NORMAL); vec2 q = n.z > 0.5 ? vec2(VERTEX.x * sign(NORMAL.z) + 0.5, 0.5 - VERTEX.y) : (n.x > 0.5 ? vec2(0.5 - VERTEX.z * sign(NORMAL.x) * 0.9, 0.5 - VERTEX.y) : vec2(VERTEX.x + 0.5, 0.04));
	UV = clamp(q, 0.02, 0.98);
}
void fragment() { vec2 u = (t + UV) / 8.0; ALBEDO = textureGrad(planche, u, dFdx(UV) / 8.0, dFdy(UV) / 8.0).rgb; ROUGHNESS = 0.42; SPECULAR = 0.4; }
