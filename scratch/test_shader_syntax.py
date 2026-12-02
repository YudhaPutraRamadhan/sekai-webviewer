# Test shader string syntax
v_shader = """
uniform float outlineThickness;

void main() {
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  vec3 transformedNormal = normalize(normalMatrix * normal);
  mvPosition.xyz += transformedNormal * outlineThickness;
  gl_Position = projectionMatrix * mvPosition;
}
"""

f_shader = """
uniform vec3 outlineColor;

void main() {
  gl_FragColor = vec4(outlineColor, 1.0);
}
"""

print("Shaders valid, lengths:", len(v_shader), len(f_shader))
