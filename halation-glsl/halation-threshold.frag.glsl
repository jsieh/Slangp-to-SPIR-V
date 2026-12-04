#version 450
layout(push_constant) uniform Push {
   vec4 SourceSize;
   vec4 OriginalSize;
   vec4 OutputSize;
   uint FrameCount;
   float HAL_THRESHOLD;
} params;

layout(std140, set = 0, binding = 0) uniform UBO {
   mat4 MVP;
} global;


layout(location = 0) in vec2 vTexCoord;
layout(location = 0) out vec4 FragColor;
layout(set = 0, binding = 2) uniform sampler2D Source;
layout(set = 0, binding = 3) uniform sampler2D Original;

void main() {
   vec3 c = pow(texture(Source, vTexCoord).rgb, vec3(2.2));
   float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
   float t = params.HAL_THRESHOLD;
   FragColor = vec4(c * smoothstep(t, t + 0.25, l), 1.0);
}
