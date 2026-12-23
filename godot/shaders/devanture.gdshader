shader_type spatial;
render_mode unshaded;
// Ampoules, et vitrines éclairées des magasins voisins : étagères et articles calculés, avec un peu de profondeur
uniform vec3 clair = vec3(1.0);
uniform float force = 4.6;
varying vec3 w; varying vec3 n;
float h(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; n = NORMAL; }
void fragment() {
	vec3 c = clair * force;
	if (n.z > 0.9 && abs(w.z - 0.31) < 0.02 && w.y > 0.45 && w.y < 2.65) {
		vec3 d = normalize(w - CAMERA_POSITION_WORLD); float k = 0.7 / max(0.25, -d.z);
		vec2 q = w.xy + d.xy * k; float t = floor(w.x / 4.4 + 0.5);
		float y = q.y / 0.52; float e = floor(y); float f = fract(y);
		float la = 0.10 + 0.13 * h(vec2(e, t)); float i = floor(q.x / la); float g = fract(q.x / la);
		float r = h(vec2(i, e + t * 7.0)); float haut = 0.30 + 0.45 * r;
		float lum = 0.55 + 0.45 * smoothstep(0.3, 2.6, q.y);
		vec3 mur = vec3(0.50, 0.30, 0.13) * lum;
		vec3 art = mix(vec3(0.40, 0.10, 0.06), mix(vec3(0.08, 0.19, 0.24), vec3(0.62, 0.50, 0.30), step(0.62, r)), step(0.33, r)) * lum * (0.75 + 0.25 * f);
		c = mur;
		if (f > 0.08 && f < 0.08 + haut && g > 0.08 && g < 0.92 && r > 0.12) c = art;
		if (f < 0.08) c = vec3(0.10, 0.05, 0.03);
		c += vec3(0.95, 0.72, 0.42) * smoothstep(0.10, 0.0, abs(w.y - 2.55)) * 0.8;
	}
	ALBEDO = c;
}
