#version 450
layout(push_constant) uniform Push {
   vec4 SourceSize;
   vec4 OriginalSize;
   vec4 OutputSize;
   uint FrameCount;
   float HAL_RADIUS;
} params;

layout(std140, set = 0, binding = 0) uniform UBO {
   mat4 MVP;
} global;


layout(location = 0) in vec2 vTexCoord;
layout(location = 0) out vec4 FragColor;
layout(set = 0, binding = 2) uniform sampler2D Source;
layout(set = 0, binding = 3) uniform sampler2D Original;

void main() {
   vec2 px = vec2(0.0, params.SourceSize.w) * params.HAL_RADIUS;
   const float k[5] = float[](0.2270270, 0.1945946, 0.1216216, 0.0540541, 0.0162162);
   vec3 acc = texture(Source, vTexCoord).rgb * k[0];
   for (int i = 1; i < 5; i++) {
      acc += texture(Source, vTexCoord + px * float(i)).rgb * k[i];
      acc += texture(Source, vTexCoord - px * float(i)).rgb * k[i];
   }
   FragColor = vec4(acc, 1.0);
}
