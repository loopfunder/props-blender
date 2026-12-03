# Bundle Format: Prop Kit in Blender

Each slot `parts/<id>/` (`k001` through `k030`) accepts **exactly two plain UTF-8 files** (`part.gltf` and `part.json`), at most **2 MiB (2,097,152 bytes)** total.

- `part.gltf`: strict glTF 2.0 JSON with base64 data-URI buffers/images, zero external URIs, 1 scene, 0 cameras/lights/skins/animations, unnormalized float32 `POSITION` accessors, PBR metallic-roughness materials, and embedded PNG/JPEG textures `<= 1024 px`.
- `part.json`: strict JSON with `title`, `note`, `licence` (`CC0-1.0` or `CC-BY-4.0`), `tool`, and `tool_version`.
- Coordinates: **metres**, glTF **Y up**, centred on `(0, 0)` with base on `Y = 0.0 m`. The street viewer and Cycles renderer place each prop at its bay along the north or south market sidewalk.
