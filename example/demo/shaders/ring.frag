#version 440

// Ring that turns: an example of the shader of a plugin, for LoadingIndicator.
// Compile with: qsb --glsl "120,150" --hlsl 50 --msl 12 -o ring.frag.qsb ring.frag

layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;

// Qt fills the values from the properties of the item that have the same name.
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float progress;   // Position in the loop, from 0 to 1.
    float thickness;  // Added by the demo. The radius of the item is 1.
    vec4 ringColor;   // Added by the demo.
};

void main() {
    vec2 point = qt_TexCoord0 * 2.0 - 1.0;
    float distance = abs(length(point) - 1.0 + thickness);
    float ring = 1.0 - smoothstep(thickness * 0.7, thickness, distance);
    float angle = atan(point.y, point.x) / 6.2831853;  // From -0.5 to 0.5.
    float tail = fract(angle - progress);
    fragColor = vec4(ringColor.rgb, 1.0) * ring * tail * qt_Opacity;
}
