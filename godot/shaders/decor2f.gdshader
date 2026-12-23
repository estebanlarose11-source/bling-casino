shader_type spatial;
render_mode cull_disabled;
// Décor fixe : matière + lumière calculée dans Blender (UV2). Le soleil, les lampes de poche, tirs et sirènes s'ajoutent en direct.
uniform sampler2D matiere : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rugo : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lumiere : source_color, filter_linear, repeat_disable;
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
	EMISSION = c * l * courant * (1.0 - metal * 0.55);
	if (translucide > 0.0) BACKLIGHT = c * translucide;
	EMISSION += c * fenetres * smoothstep(0.45, 0.9, c.r) * smoothstep(0.02, 0.3, c.r - c.b) * vec3(1.0, 0.72, 0.4);
}
