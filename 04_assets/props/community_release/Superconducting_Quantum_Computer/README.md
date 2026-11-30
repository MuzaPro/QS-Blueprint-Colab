# Superconducting Quantum Computer (dilution refrigerator) — free Blender asset

A generic superconducting quantum computer, ready for science explainers, documentaries, lab scenes and motion graphics. The gold "chandelier" (the cryostat insert of a dilution refrigerator) hangs in an aluminium support frame, with its pulse-tube plumbing, cable looms, control-electronics rack, compressor cabinet and gas cylinders.

![Hero](renders/Superconducting_QC_01_hero.jpg)

| | |
|---|---|
| **Blender** | Made in Blender 5.2 (Cycles). Use 5.2 or newer; older versions may lose node features |
| **Licence** | CC0 1.0 (public domain): use it for anything, commercial included, no credit required |
| **Scale** | Real-world metres. Frame about 7.8 × 5 × 6 m; the chandelier is about 3.5 m tall |
| **Origin** | Floor centre (`SCQC_root`). Front faces −Y |
| **Geometry** | 43 objects, about 1.8 M triangles at render quality (lighter in the viewport) |
| **Materials** | 48, all named `SCQC_…`. Procedural, apart from one CC0 metal texture set (ambientCG Metal028) and generated screen images, all packed |
| **File** | One self-contained .blend: everything packed, no add-ons, no linked libraries |

## What's inside

The asset is the collection **`SCQC_Superconducting_Quantum_Computer`**. Its sub-collections are:

| Collection | Contents |
|---|---|
| `SCQC_Chandelier (cryostat insert)` | Stage plates, central column, coax lines with thermalisation loops, twisted-pair wiring, plate clamps, circulator stack, readout blocks and SMA connectors, QPU package and chip with flex cables |
| `SCQC_Frame_And_Services` | Aluminium support frame, pulse-tube cold head and plumbing on top, cable looms |
| `SCQC_Electronics_And_Gas` | Control-electronics rack, compressor cabinet with monitor, scroll pump and bellows, gas cylinders |
| `SCQC_Vacuum_Can (optional, hidden)` | The outer vacuum can that closes the fridge. Hidden by default; unhide it for the "closed, running" look |

A separate collection, **`Showcase (not part of asset)`**, holds the studio used for the preview renders: a cyclorama, three area lights and four cameras (`CAM_Hero`, `CAM_Chandelier`, `CAM_QPU`, `CAM_Front`). Appending the asset never brings it along.

## How to use it

- **Asset Browser (recommended):** in *Preferences → File Paths → Asset Libraries*, add the folder that holds this .blend. The model appears under the **Quantum Computing** catalogue; drag it into your scene. Blender adds it as a collection instance; choose *Realize* in the drop options (or *Object → Apply → Make Instances Real*) if you want to edit the parts.
- **Append:** *File → Append →* this .blend *→ Collection → `SCQC_Superconducting_Quantum_Computer`*.
- **Move it as one piece:** move, rotate or scale `SCQC_root`.
- **Closed fridge:** unhide `SCQC_Vacuum_Can` (viewport and render) to cover the chandelier.
- **Depth of field:** `SCQC_Focus_Target` is an empty in the middle of the chandelier; use it as the camera's focus object.
- **Performance:** subdivision and curve resolution are lower in the viewport than at render time. The cable looms are the heaviest objects; hide `SCQC_Cable_Looms` while you lay out a shot.

## The science, briefly (to keep explainers truthful)

- Superconducting qubits are tiny circuits on a chip (the **QPU**) that only behave quantum-mechanically a few thousandths of a degree above absolute zero.
- The **dilution refrigerator** gets them there. Each **plate** of the chandelier is colder than the one above, from about 50 K at the top down to about 10 mK at the bottom (mixing-chamber) plate, where the QPU hangs.
- **Coax lines** carry microwave pulses down to control and read the qubits; the **loops** and attenuators shed heat at each stage. Readout signals come back up through amplifiers and circulators.
- In operation, the chandelier is sealed inside nested **vacuum cans and radiation shields** (the optional can). The open, golden chandelier is how these machines are usually photographed, not how they run.
- The **pulse tube** on top and the **compressor** and **gas-handling** kit provide the cooling; the **rack** holds the room-temperature control electronics.

This is a **generic** machine: it shows what this kind of computer looks like without copying any company's design.

## Credits and licence

Modelled by **Muza Science** for an animated explainer film, and released under CC0. You don't have to credit us, but if you do, we'd love to see what you make.

- `SCQC_ambientCG_Metal028_*` textures: [ambientCG](https://ambientcg.com) Metal028 (CC0).

## About Muza Science

We make visual science communication for researchers: 3D animation and interactive demonstrations that help peers engage with a publication, a conference talk or a grant application. We release models like this one because we'd like to see more science explained visually. If you're a researcher with a story to tell, or an artist who'd like to collaborate, say hello at **[muzascience.com](https://muzascience.com)**.
