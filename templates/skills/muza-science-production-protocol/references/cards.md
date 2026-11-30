<!--
OPTIONAL MODULE for projects that put 2D graphics (cards, screens, diagrams, labels) into a 3D scene
as textured planes. Paste the sections you need into AGENTS.md or keep this as a linked guide.
Combines an earlier HTML-props guide with what the QS Blueprint film learned (Blender, Nov 2026).
-->

# 2D cards in 3D scenes: notes for agents

A **card** is a 2D graphic (logic diagram, UI screen, data readout, label) authored outside the 3D app, exported as an image or video, and placed in the scene on a flat plane.

## The key idea: black is transparent

Cards are made on a **pure black background**, and in the 3D scene **the image's value drives alpha**:

```
alpha  = value = max(R, G, B)
shader = Emission(colour) mixed with Transparent by (1 − alpha)
```

- Black (`#000000`) is fully transparent; everything else shows, and glows, in proportion to its brightness. Lines come out premultiplied, so soft edges and glows blend cleanly.
- No alpha channel is needed, so plain MP4/JPG exports work.

**Design consequences:**

- The background must be exactly `#000000`, never near-black.
- **Dark colours become see-through.** A dark brand navy reads as faint and transparent. Use it at high strength or swap in a lighter tint for anything that must read.
- There's no dark UI chrome: anything meant to be seen must be clearly brighter than black. If a card needs a solid backing, add it as a separate plane behind (e.g. a dark plate at partial alpha).
- White and light colours read strongest: use them for text, lines and key accents. Glows and halos look intentional.

## Authoring

Any tool that renders to black works (HTML, After Effects, Blender's 2D view, Figma for stills). HTML has worked well for agent-built cards:

- **One self-contained file** per card version: fonts and images local (no CDNs), a fixed-size stage (`1920×1080`, or the size the plane needs), `body { background:#000 }`.
- **Named layer groups** in an SVG stage, back to front.
- **Animate with `requestAnimationFrame` only**, driven by elapsed time. No CSS animations or `setInterval`; never register the same function with rAF twice.
- **One-shot sequences:** a timer registry (`after(ms, fn)` + `killAll()`) so the sequence can be replayed on click while designing.
- **Seamless loops:** every period and spawn interval is a whole division of `LOOP_MS`; record exactly one loop.
- **Frame rate and length match the film** (e.g. 25 fps). Record the full sequence plus a 1–2 s tail.
- File naming: `<NN> Card · <name>_v<N>.html / .mp4 / .jpg`, numbered by the card's place in the film.

### Export

- **Stills:** a headless browser screenshot (Puppeteer/Playwright) at 1× or 2× size.
- **Video:** Playwright `recordVideo` → WebM → ffmpeg to H.264 MP4 (`-pix_fmt yuv420p`). For frame-exact timing, step a virtual clock and screenshot each frame instead of recording in real time.
- Check the exported first and last frames for pure black edges and the expected timing.

## Putting a card in the scene

- **Plane at the right aspect ratio**, UVs filling 0–1. Material: Image Texture → value-as-alpha shader above. Emission strength is a look decision: higher for screens that should bloom, about 1 for diagrams that should read flat.
- **Video textures:** Image Texture set to Movie, Auto Refresh on, frame count = the clip's length.
  - Use **Start Frame** to place the clip on the timeline, not Offset. With Offset a cyclic clip can go blank before the cut.
  - **Each card object needs its own image datablock**, even if two cards use the same file. When they share one, EEVEE and Material Preview show the same frame on both, so changing one card's timing seems to do nothing (Cycles is right either way).
  - Record the mapping in the unit's notes: "card frame 50 = scene frame 1".
- **Card that should read as a flat overlay:** parent it to the camera (via an empty), at the focus distance, scaled to fill the frame. It stays sharp, keeps its pixel size and can slide on cue. Make it visible to camera rays only, so it doesn't light or reflect in the scene.
- **Card that lives in the world** (a hologram, a screen, a panel over the hardware): place it like an object; decide whether it should cast light, appear in reflections or be motion-blurred.
- **Masking part of a card** (words that compete with a title): multiply alpha by 0 inside a UV box, switched by a keyed custom property. Measure the box on the exported frames.
- **Reveals:** avoid pop-ups. A feathered alpha wipe driven by an empty (mask node group: object coordinates → smoothstep) or a fade keyed on a custom property both read as premium. Have the wipe follow the card's own reading direction.
- **Hand-offs between shots:** when the next shot starts on the card, match its frame and framing exactly so the cut or dissolve is invisible.

## Checklist

- [ ] Background pure `#000000`; dark colours checked for see-through
- [ ] Brand fonts and colours only; fonts load locally
- [ ] Animation timing matches the narration and the film's frame rate
- [ ] Exported file checked (first/last frame, length, edges)
- [ ] In the scene: value-as-alpha material, own image datablock, Start Frame set, ray visibility decided
- [ ] Card-to-scene frame mapping and any masks recorded in the unit's notes
