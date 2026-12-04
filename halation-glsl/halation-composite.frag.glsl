#version 450
layout(push_constant) uniform Push {
   vec4 SourceSize;
   vec4 OriginalSize;
   vec4 OutputSize;
   uint FrameCount;
   float HAL_STRENGTH;
   float HAL_WARMTH;
} params;

layout(std140, set = 0, binding = 0) uniform UBO {
   mat4 MVP;
} global;


layout(location = 0) in vec2 vTexCoord;
layout(location = 0) out vec4 FragColor;
layout(set = 0, binding = 2) uniform sampler2D Source;
layout(set = 0, binding = 3) uniform sampler2D Original;

void main() {
   vec3 base = pow(texture(Original, vTexCoord).rgb, vec3(2.2));
   vec3 glow = texture(Source, vTexCoord).rgb;
   vec3 tint = mix(vec3(1.0), vec3(1.0, 0.45, 0.25), params.HAL_WARMTH);
   vec3 col = base + glow * tint * params.HAL_STRENGTH;
   FragColor = vec4(pow(col, vec3(1.0 / 2.2)), 1.0);
}
