# Contributing to Prop Kit in Blender

Model any open street prop (`k006` through `k030`) in Blender 4 or newer in prop-local metres (centred on `X = 0, Y = 0`, resting flat on `Z = 0.0 m`).

## Export and check locally

```sh
/opt/homebrew/bin/blender -b my_prop.blend --disable-autoexec --python-exit-code 1 \
  -P tools/blender/export_part.py -- \
  --slot k006 \
  --title "Wayfinding Fingerpost Sign" \
  --note "Fluted cast-iron street signpost with bevelled blades and turned brass acorn finial." \
  --licence CC-BY-4.0

node tools/desk-check/local.mjs parts/k006
```

Submit the two UTF-8 files (`part.gltf` and `part.json`, at most 2 MiB total) in the `loopfunder-bundle-v1` JSON envelope. Once accepted, your handle appears on the prop's maker plate in the street scene and in the prop kit credits list.
