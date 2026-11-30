# Claude Code skills

## muza-science-production-protocol

The production protocol and workflows for Muza Science animated explainer videos, distilled from the QS Blueprint film (Nov 2026): documentation first, file system and versioning, protecting hand edits, the GPU render protocol (90 s work / 30 s cool-down), solid playblasts for timing, EXR look drafts, truthful science and brand.

**Install** (one of):

- For yourself, in every project: copy the folder to `%USERPROFILE%\.claude\skills\muza-science-production-protocol\`.
- For everyone working in one repo: copy it to `<repo>\.claude\skills\muza-science-production-protocol\`.

Claude Code loads it automatically when the work matches (shots, renders, playblasts, .blend edits).

**Keep copies in sync.** The working copy is the one in `%USERPROFILE%\.claude\skills\`. After changing either copy, copy it over the other one.

**Differs from `../agent-guides/`:** the render template here defaults to the studio GPU rule (`FRAMES_PER_BATCH=0`, `RENDER_WINDOW_SEC=90`, `COOLDOWN_SEC=30`) with a look-ahead, so a frame only starts if it fits in the window. The one in `agent-guides/rendering/` still rests every 5 frames for 60 s.
