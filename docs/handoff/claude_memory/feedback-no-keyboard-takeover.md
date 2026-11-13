---
name: feedback-no-keyboard-takeover
description: "User stopped a tool call that sent Escape keystrokes to the AutoCAD window; do not drive the user's keyboard or foreground window without asking."
metadata:
  node_type: memory
  type: feedback
  originSessionId: daa5e3b9-5158-46f4-9bcf-025df2baa1bc
  modified: 2026-11-12T13:08:25.085Z
---

On 2026-11-08 the user interrupted a Bash/Python call that brought AutoCAD to the foreground and posted Escape keystrokes to clear a stuck DVIEW prompt (the user was using the machine at the time).

**Why:** sending keystrokes or changing the foreground window interferes with whatever the user is doing on screen; they want to stay in control of their desktop.

**How to apply:** when AutoCAD is blocked by an open prompt or dialog, say so and ask the user to press Esc / close it themselves (or ask before any keystroke/foreground automation). Prefer COM/LISP-only automation; related: [[project-techfest-autocad-mcp]].
