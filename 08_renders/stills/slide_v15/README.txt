Quantum Source - architecture stills for slides (v15, 29 Nov 2026)
====================================================================

Transparent background, designed for dark slides (pure black #000).
The logic card has been left out on purpose: these show the hardware only.

FILES
-----
Two views. Each comes in two versions of the same image:
  *.png        8-bit RGBA - use this one; it opens in every tool
  *_16bit.png  16-bit RGBA - same image, full quality, for heavy grading or retouching

  QS_architecture_topdown_transparent.png
      Flat top-down plan of the whole layout (orthographic: no perspective).
  QS_architecture_angled_transparent.png
      Three-quarter view from the front and above (about 55 degrees down).
      The station-label strip is raised ~40 degrees toward the viewer so the labels read upright.

BACKGROUND VERSION (angled only)
--------------------------------
  QS_architecture_angled_background.png        (8-bit RGB, + _16bit.png)
      Not transparent: a dark glossy floor with a soft pool of light behind the hardware,
      falling off to near black at the edges. Same framing and size as the angled
      transparent image. The station numbers (01-05) are in brand cyan #4DDDEC here.
      Made to sit in a panel/frame on the dark slide, like the reference.

OPTIONAL LAYER - SHADOW
-----------------------
  QS_architecture_topdown_transparent_shadow.png
  QS_architecture_angled_transparent_shadow.png
      A soft contact shadow only (black, varying alpha), at the same size and position
      as the main image. Place it UNDER the main image, aligned exactly.
      On a black slide it is invisible, so leave it off there. It only does something on
      a lighter background (grey, white, photo).

NOTES
-----
- Sizes: top-down 4000 x 2088 px, angled 4000 x 1834 px. Each shadow layer is the same size as its view, so the layers line up 1:1.
- There is an even margin of about 4.5 % on all sides. Nothing is cropped, so you can crop or scale freely.
- Station labels (01 SINGLE-PHOTON GENERATORS ... 05 CLASSICAL PROCESSOR, 03 ROUTER,
  DELAY LINES, READOUT) are part of the floor drawing and get too small to read at slide size.
  We suggest setting them as live text in the slide (brand font Overpass / Overpass Mono)
  and, if needed, covering the rendered ones.
- The edges of the sketch lines and the glass are semi-transparent by design. On a
  light background they can show a faint light fringe; they are tuned for dark backgrounds.

SOURCE (for the 3D team)
------------------------
Blender 5.2, Cycles, frame 3146 of 05_shots/SH_18/sh_18_architecture_intro_15.blend.
Built by 05_shots/SH_18/sh18_slide_v15_build.py into the copies
sh_18_architecture_slide_v15_{topdown,angled}[_shadow].blend (same folder).
The mockups/ folder holds previews for internal checking only.
