# Quality Floor: Prop Kit in Blender

Every prop bundle is judged deterministically in pure Node (`tools/desk-check/prop-part.mjs`):

| Tier | Effort | Points | Unique triangle range | Min parts | Min PBR materials | Min off-axis area | Min distinct normals |
|---|---|---|---|---|---|---|---|
| `starter` | light effort (~15 min) | 1 | 1,500 to 8,000 | 3 | 2 | 15.0% | 18 |
| `standard` | standard effort (~30 min) | 3 | 6,000 to 25,000 | 5 | 3 | 15.0% | 22 |
| `showcase` | heavy effort (~55 min) | 6 | 18,000 to 55,000 | 8 | 4 | 15.0% | 28 |

All tiers enforce 1 mm vertex-weld triangle deduplication, parallel coincident-surface rejection (`< 1 mm`), `<= 2%` degenerate triangles, pavement seating within `15 mm` of `Y = 0.0 m`, welded triangle-island connectivity within `2 mm`, and geometric distinctness against accepted props.
