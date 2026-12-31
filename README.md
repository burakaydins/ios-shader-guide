# ios-shader-guide

A Claude Code skill for writing SwiftUI and Metal shaders on iOS, by [Burak Aydın](https://github.com/burakaydins). Ask for a ripple, a glitch or a holographic card and Claude writes the `.metal` file and the SwiftUI view together, with the right modifier, argument types and `maxSampleOffset`. It can also port Shadertoy/GLSL code and help when an effect silently doesn't show up.

[![build](https://github.com/burakaydins/ios-shader-guide/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/burakaydins/ios-shader-guide/actions/workflows/build.yml)
[![iOS 17+](https://img.shields.io/badge/iOS-17%2B-blue)](#requirements)
[![Swift](https://img.shields.io/badge/SwiftUI-Metal-orange)](skills/ios-shader-guide/examples/ShaderLab)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

<p align="center"><img src="docs/demo.gif" width="320" alt="Plasma, swirl, tap ripple and dissolve shaders running in the ShaderLab demo app"></p>

## What is this?

A shader is a small program that runs on the GPU once for every pixel of a view and decides that pixel's color or position. Since iOS 17, SwiftUI lets you attach one to any view with a single modifier. That's how apps get effects you can't build from stacks and gradients: the wave that spreads from your finger, a card that shimmers as you tilt it, an image that burns away when you delete it. Everything in the GIF above is a shader running on a plain SwiftUI view.

They are hard to get right, though. Shaders are written in Metal Shading Language, a C++ dialect with its own types and math, and the glue between Swift and Metal fails silently. Pass a `float` where the shader expects a color, or forget one attribute on the function, and the app builds and runs, but the effect never appears. There is no error and nothing to set a breakpoint on.

This repo is two things:

1. A skill for Claude. A skill is a folder of instructions and reference docs that Claude Code loads when a task needs it. This one teaches Claude the SwiftUI shader API as Apple documents it, 21 tested recipes, how to port shaders from Shadertoy, and how to track down an effect that won't show. You describe the effect in plain words ("make this card ripple where I tap") and get back a `.metal` file and the SwiftUI code that uses it, with the units of every parameter spelled out.
2. ShaderLab, a demo app. Every recipe runs in a small iPhone app, so you can see an effect, touch it and copy its code before you put it in your own project. You don't need Claude to use it.

## Install

```bash
npx skills add burakaydins/ios-shader-guide --skill ios-shader-guide
```

Or copy `skills/ios-shader-guide` into `~/.claude/skills/` (for you) or `.claude/skills/` inside a project. Copy the whole folder, since `SKILL.md` points into `references/` and `examples/`.

It also works in Claude.ai and in other agents that read the `SKILL.md` format. The docs are in English and Claude answers in whatever language you write in.

## Things to ask

```
Add a light sweep across this card in SwiftUI.
Convert this Shadertoy shader to SwiftUI: <paste mainImage>
My colorEffect compiles but nothing shows up. Why?
Make a ripple that starts where the user taps.
This layerEffect drops frames in a List on iPhone 12. How do I profile it?
I want a wobbling sphere with RealityKit CustomMaterial.
```

You don't have to say "shader". Asking for a glow, a wave or a pixelate effect is enough for the skill to load.

## The demo app

![ShaderLab demos](docs/demos.jpg)

`examples/ShaderLab` has every recipe wired into a small app. Open `ShaderLab.xcodeproj`, pick your team and a bundle ID under Signing, and run it. Three launch arguments help with testing: `-demo plasma` opens one demo directly, `-showFPS` puts a frame counter on screen, and `-autoDrive` moves the sliders and touch points for you.

## What's in the skill

There are 21 recipes, covering `colorEffect`, `distortionEffect`, `layerEffect` and shaders used as a `ShapeStyle` on text. The full list: plasma, aurora, vignette, shimmer, duotone, film grain, scanlines, holographic card, noise dissolve, gradient text, metaballs, Voronoi cells, a raymarched sphere, chromatic aberration, pixelate, tap ripple, magnifier lens, glitch, glow, wave and swirl. `advanced-techniques.md` adds SDF shapes, noise, a dot grid and a progress ring.

On the Swift side, `swift-patterns.md` shows how to feed time, touch, scroll position and device tilt into a shader. It also covers view transitions driven by a shader, chaining several effects, and Reduce Motion.

For Shadertoy ports there's a GLSL to MSL table (`mod` vs `fmod`, `atan`, `inout`, flipping the y axis). A wrapper pattern lets you keep a big shader body almost as it is. Before converting anything, the skill warns about Shadertoy's default CC BY-NC-SA license.

Debugging starts with a checklist for "the effect doesn't appear": wrong function name, missing `[[ stitchable ]]`, argument order or type, a UIKit-backed view. There are also a dictionary of compile errors, small shaders that show a value as a color, and steps for the Xcode Metal debugger.

When SwiftUI isn't the right tool, the skill says so and points to RealityKit `CustomMaterial`, ShaderGraph, `MTKView` or Core Image.

```
skills/ios-shader-guide/
├── SKILL.md              workflow and API facts Claude reads first
├── TESTING.md            how to test the demos, expected look of each one
├── references/           concepts, MSL primer, recipes, Swift patterns,
│                         Shadertoy porting, advanced techniques, debugging,
│                         RealityKit/ShaderGraph, links
├── examples/ShaderLab/   demo app (Xcode project, .metal files, helpers)
└── tools/                doc generator, argument checker, syntax checker
```

## Requirements

SwiftUI shader modifiers need iOS 17, macOS 14, tvOS 17 or visionOS 1. watchOS isn't supported. You need Xcode to compile shaders. From Xcode 26 the Metal compiler is a separate download; if the build complains about a missing Metal Toolchain, run:

```bash
xcodebuild -downloadComponent MetalToolchain
```

## How it's checked

Shader mistakes in SwiftUI rarely fail loudly. If a Swift argument has the wrong type or comes in the wrong order, the build succeeds and the effect just doesn't draw. So the repo checks the parts that the compiler skips:

- `tools/check_arguments.py` reads every `ShaderLibrary` call in the demo app and compares it with the `[[ stitchable ]]` signature in the `.metal` files: count, order and type, including the `half4` that `.color` becomes and the extra count parameter of array arguments.
- The recipe docs are generated from the `.metal` files, so the code people copy from `recipes.md` is the code that compiles in the demo.
- `tools/check_snippets.py` type-checks every Swift snippet in the docs, in Swift 5 and Swift 6 mode.
- [GitHub Actions](.github/workflows/build.yml) runs these checks and builds the demo app on every push.

Running the demos turned up three bugs that compiled fine. The metaballs orbited outside a portrait view, the raymarched sphere was too close to the camera to fit its frame, and the ripple faded in under half a second. All three are fixed.

## Testing

Last tested on 2026-12-31 with Xcode 26.3 and the iOS 26.2 Simulator. The speed row is from 2026-11-21, on an iPhone 13 with iOS 26.7.3.

| | Result |
|---|---|
| `.metal` files | Compile and link into one library |
| Demo app | Builds for iOS 17+ in Debug and Release |
| Swift arguments vs. shader parameters | All 29 calls match (`tools/check_arguments.py`) |
| Swift snippets in the docs | All 35 type-check in Swift 5 and 6 mode (`tools/check_snippets.py`) |
| Looks | All 29 demos checked against `TESTING.md` from Simulator screenshots, the interactive ones while moving |
| Reduce Motion | Stops the animation (checked on plasma) |
| Speed | About 60 fps on iPhone 13 over 10 s in the 26 demos that existed then, with nobody touching the screen |

The fps number counts main-thread frames, so it won't catch a shader that is slow on the GPU. Use Instruments for that. Ripple, lens, swirl and dissolve were idle during that run, and metaballs, the sphere and ripple have changed since, so measure those yourself before relying on them. Older devices haven't been measured. The RealityKit example compiles but hasn't been run. The Xcode Metal debugger steps come from Apple's docs and haven't been tried on a SwiftUI shader yet.

If something breaks on your device, open an issue with the Xcode and iOS versions, the device, and the error text.

## Contributing

The code in `recipes.md`, `shadertoy-to-msl.md`, `advanced-techniques.md` and `performance-debugging.md` is copied from `examples/ShaderLab/*.metal`. Edit the `.metal` file, then run:

```bash
python3 skills/ios-shader-guide/tools/build_recipes.py
python3 skills/ios-shader-guide/tools/check_arguments.py
python3 skills/ios-shader-guide/tools/check_snippets.py
```

and build the demo app. Without Xcode, `tools/syntax_check.py` does a rough syntax pass.

## About

I'm Burak Aydın, an iOS developer.

What I did here: wrote the skill and its reference docs, the 21 recipes and the ShaderLab app; wrote `check_arguments.py` and the doc generator; set up the GitHub Actions build; and ran every demo on the Simulator and an iPhone 13, which is how the three bugs above were found and fixed.

Issues and pull requests are welcome, especially results from devices I haven't tested.

## Credits

Apple's documentation for SwiftUI `Shader`, the shader modifiers, Xcode's shader debugging articles, RealityKit and ShaderGraph is paraphrased here; Apple holds the copyright. The cosine palette, SDF and smooth-min ideas come from Inigo Quilez's articles, and the sine-free hashes follow Dave Hoskins. All shader code in this repo was written for it, including the Shadertoy-style examples.

## License

MIT. See [LICENSE](LICENSE).
