shader_type spatial;
render_mode cull_disabled;
// Décor fixe : matière + lumière calculée dans Blender (UV2). Le soleil, les lampes de poche, tirs et sirènes s'ajoutent en direct.
uniform sampler2D matiere : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rugo : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lumiere : source_color, filter_linear, repeat_disable;
uniform sampler2D direction : filter_linear, repeat_disable; // d'où vient la lumière (calculée)
uniform vec3 teinte : source_color = vec3(1.0);
uniform float rugosite = 0.8;
uniform float metal = 0.0;
uniform float brillant = 0.5;
uniform float relief_k = 0.0;
uniform float translucide = 0.0;
uniform float fenetres = 0.0;
global uniform float courant;
void fragment() {
	vec3 c = texture(matiere, UV).rgb * teinte;
	ALBEDO = c;
	ROUGHNESS = clamp(rugosite * texture(rugo, UV).g, 0.03, 1.0);
	METALLIC = metal;
	SPECULAR = brillant;
	if (relief_k > 0.0) { NORMAL_MAP = texture(relief, UV).rgb; NORMAL_MAP_DEPTH = relief_k; }
	vec3 l = texture(lumiere, UV2).rgb * 4.0;
	// la lumière calculée garde sa direction : relief et reflets, même sans lampe en direct
	vec3 w = texture(direction, UV2).rgb * 2.0 - 1.0; float net = clamp(length(w), 0.0, 1.0); vec3 d = normalize((VIEW_MATRIX * vec4(w, 0.0)).xyz + 1e-5); vec3 n = NORMAL;
	if (relief_k > 0.0) { vec3 q = texture(relief, UV).rgb * 2.0 - 1.0; q.xy *= relief_k * 1.3; q.z = sqrt(max(0.05, 1.0 - dot(q.xy, q.xy))); n = normalize(TANGENT * q.x + BINORMAL * q.y + NORMAL * q.z); }
	float base = max(0.22, dot(NORMAL, d)); l *= mix(1.0, clamp(max(0.0, dot(n, d)) / base, 0.0, 1.9), net * 0.85);
	float r = max(ROUGHNESS, 0.16) + 0.06; float a2 = r * r * r * r; float nh = max(0.0, dot(n, normalize(VIEW + d))); float g = nh * nh * (a2 - 1.0) + 1.0; vec3 f0 = mix(vec3(0.08 * brillant), c, metal);
	vec3 reflet = l * f0 * min(a2 / (g * g), 30.0) * 0.25 * net * net;
	EMISSION = (c * l * (1.0 - metal * 0.55) + reflet) * courant;
	if (translucide > 0.0) BACKLIGHT = c * translucide;
	EMISSION += c * fenetres * smoothstep(0.45, 0.9, c.r) * smoothstep(0.02, 0.3, c.r - c.b) * vec3(1.0, 0.72, 0.4);
}
