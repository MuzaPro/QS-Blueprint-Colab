# Neutral-Atom Quantum Computer — free Blender asset

A generic neutral-atom quantum computer, ready for science explainers, documentaries, lab scenes and motion graphics. A glass-doored enclosure holds an optical table with a vacuum chamber, magnetic coils, optics and red trapping lasers that hold a glowing array of atoms. Control racks full of instruments stand beside it. It carries the fictional **Generic Quantum** brand.

![Hero](renders/Neutral_Atom_QC_01_hero.jpg)

| | |
|---|---|
| **Blender** | Made in Blender 5.2 (Cycles). Use 5.2 or newer; older versions may lose node features |
| **Licence** | CC0 1.0 (public domain): use it for anything, commercial included, no credit required |
| **Scale** | Real-world metres. About 4.4 × 2.2 × 2.5 m |
| **Origin** | Floor centre (`NAQC_root`). Front faces −Y |
| **Geometry** | 38 objects, about 5 M triangles at render quality (most of it smooth cables and coils; far lighter in the viewport) |
| **Materials** | 42, all named `NAQC_…`, all procedural apart from the packed logo image |
| **Animation** | Action `NAQC_Door_R_Slide_Open`: the right door slides open over frames 1–166 |
| **File** | One self-contained .blend: everything packed, no add-ons, no linked libraries |

## What's inside

The asset is the collection **`NAQC_Neutral_Atom_Quantum_Computer`**. Its sub-collections are:

| Collection | Contents |
|---|---|
| `NAQC_Enclosure` | Plinth, hood frame, back wall, side glass, sliding doors, crown with warm LED strips, logo panels |
| `NAQC_Optical_Table` | Optical table and optics: mirrors, lenses, mounts, lasers and modulators |
| `NAQC_Vacuum_System` | Vacuum cell and chamber, ports and viewports, ion pumps, magnetic coils |
| `NAQC_Control_Racks` | Instrument rack and door, service cabinet, patch cables |
| `NAQC_Cables` | Main cables, fibres and coil leads |
| `NAQC_Lasers_And_Atoms (optional)` | The red laser beams and the glowing atom array. Hide them for a powered-off machine |
| `NAQC_Cable_Mess (optional)` | Untidy lab cables, zip ties and a power strip. Hide them for a clean showroom look |
| `NAQC_Helpers` | `NAQC_Focus_Target_Atoms`, an empty at the atom array, for depth of field or a camera dive |

A separate collection, **`Showcase (not part of asset)`**, holds the studio used for the preview renders: a cyclorama, three area lights and four cameras (`CAM_Hero`, `CAM_Chamber`, `CAM_Front`, `CAM_Rack`). Appending the asset never brings it along.

## How to use it

- **Asset Browser (recommended):** in *Preferences → File Paths → Asset Libraries*, add the folder that holds this .blend. The model appears under the **Quantum Computing** catalogue; drag it into your scene. Blender adds it as a collection instance; choose *Realize* in the drop options if you want to edit parts or play the door animation.
- **Append:** *File → Append →* this .blend *→ Collection → `NAQC_Neutral_Atom_Quantum_Computer`*.
- **Move it as one piece:** move, rotate or scale `NAQC_root`.
- **Door:** the slide plays on frames 1–166. To retime it, move or scale the keys of `NAQC_Door_R` in the Dope Sheet, or push the action into the NLA and place the strip where you need it.
- **Variants:** toggle the two *optional* collections (eye and camera icons in the Outliner).
- **Your own brand:** the logo is the image `NAQC_Generic_Quantum_Logo`, used by the materials `NAQC_Logo_Generic_Quantum_A/B`. Replace the image to rebrand both panels.

## The science, briefly (to keep explainers truthful)

- The qubits are **single neutral atoms** (often rubidium or strontium), held in an ultra-high **vacuum** so nothing bumps into them.
- **Lasers** cool the atoms to microkelvin temperatures, and tightly focused beams called **optical tweezers** hold each atom in place, arranged in a grid. The atoms themselves are far too small to see; the glowing dots are a visual stand-in.
- More lasers drive the qubits. Briefly exciting atoms into large **Rydberg states** lets neighbours interact, which is how they become entangled.
- The **coils** make the magnetic fields used while trapping and cooling; the **racks** hold lasers' drivers, RF sources and control electronics. Unlike superconducting machines, the atoms need no dilution refrigerator.

This is a **generic** machine: it shows what this kind of computer looks like without copying any company's design. "Generic Quantum" is a fictional brand.

## Credits and licence

Modelled by **Muza Science** for an animated explainer film, and released under CC0. You don't have to credit us, but if you do, we'd love to see what you make.

## About Muza Science

We make visual science communication for researchers: 3D animation and interactive demonstrations that help peers engage with a publication, a conference talk or a grant application. We release models like this one because we'd like to see more science explained visually. If you're a researcher with a story to tell, or an artist who'd like to collaborate, say hello at **[muzascience.com](https://muzascience.com)**.
