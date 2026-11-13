---
name: feedback-render-in-cloud
description: "Renders (videos, photoreal stills) must run on cloud hardware at the best available quality, never on the user's local GPU; CAD modelling and CPU simulation stay local."
metadata:
  node_type: memory
  type: feedback
  originSessionId: daa5e3b9-5158-46f4-9bcf-025df2baa1bc
  modified: 2026-11-13T05:05:26.507Z
---

On 2026-11-13 the user said: "use cloud for rendering not my local gpu, and in cloud use the best available quality". This covers the simulation video and any AutoCAD or Blender photoreal render.

**Why:** the user does not want renders loading their PC. Earlier they deferred the AutoCAD showcase render, which needed about 20 min with hands off the machine.

**How to apply:**
- Build the CAD in AutoCAD and run the Python simulations locally. Neither is a render.
- Package every render job for the cloud. For the drone flight that is `render/v21_1_flight/`, a Blender Cycles package with a 4K/60 `max` preset; the build steps are in `tools/render/`.
- On 2026-11-13 cloud sessions were unavailable: the app reported cloud "not_on_screen", and the project has no GitHub remote, which a cloud session needs. Getting the package to the cloud needs the user's go-ahead, because pushing to GitHub publishes it. Ask; never push unasked.

Related: [[feedback-no-keyboard-takeover]], [[project-techfest-autocad-mcp]].
