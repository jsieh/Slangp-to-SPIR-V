#version 450
// Halation em UMA passada (efeito de tela de SPIR-V custom, sem .slangp e sem relação com hash de programa do jogo).
// Compile:  glslangValidator -V present.frag -o present.frag.spv      e copie para <shaders>/custom/present.frag.spv
layout(set = 0, binding = 0) uniform sampler2D img;
layout(push_constant) uniform Push {
    vec4 OutputSize; // (largura, altura, 1/largura, 1/altura) da tela
    uint FrameCount;
} params;
layout(location = 0) in vec2 uv;
layout(location = 0) out vec4 cor;

const float HAL_THRESHOLD = 0.45; // brilho (linear) a partir do qual o pixel irradia
const float HAL_RADIUS = 4.0;     // espaçamento entre as amostras, em pixels (alcance = 2 x isto)
const float HAL_STRENGTH = 0.6;
const float HAL_WARMTH = 0.6;

vec3 brilho(vec2 p) {
    vec3 c = texture(img, p).rgb;
    c = c * c; // gama ~2.0 (mais barato que pow 2.2 em 25 amostras)
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    return c * smoothstep(HAL_THRESHOLD, HAL_THRESHOLD + 0.25, l);
}

void main() {
    vec2 px = params.OutputSize.zw * HAL_RADIUS;
    const float w[5] = float[](0.0625, 0.25, 0.375, 0.25, 0.0625); // binomial 5: soma 1
    vec3 glow = vec3(0.0);
    for (int y = -2; y <= 2; y++) {
        for (int x = -2; x <= 2; x++) {
            glow += brilho(uv + vec2(float(x), float(y)) * px) * (w[x + 2] * w[y + 2]);
        }
    }
    vec3 base = pow(texture(img, uv).rgb, vec3(2.2));
    vec3 tint = mix(vec3(1.0), vec3(1.0, 0.45, 0.25), HAL_WARMTH);
    vec3 col = base + glow * tint * HAL_STRENGTH;
    cor = vec4(pow(col, vec3(1.0 / 2.2)), 1.0);
}
