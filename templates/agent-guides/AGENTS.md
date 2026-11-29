<!--
TEMPLATE: project guide for AI agents (Claude Code, Codex, etc.).
Derived from the QS Blueprint film (Blender, Nov 2026). Replace every <placeholder>,
delete sections that don't apply, and delete these comments.

How the set fits together:
  CLAUDE.md            a thin pointer that imports this file (so other agents can read AGENTS.md too)
  AGENTS.md            this file: WHY. Purpose, story, domain knowledge, what each unit is for
  <unit>/AGENTS.md     per unit (shot, scene, chapter, module): HOW. Objects, scripts, traps, change log
                       Template: UNIT_AGENTS.md

"Unit" = whatever the project is split into: a shot, a scene, an asset, a chapter, a page.
-->

# <Project name>: guide for agents

Last updated: <YYYY-MM-DD>. Start here, then read the `AGENTS.md` in the folder of the unit you're working on.

- **This file** holds the purpose, the domain knowledge and what each unit is for.
- **Unit files** hold the technical detail: objects, node groups, scripts, bakes, render settings, change log.

**How to read it:** plain statements come from the user, the brief or the project's own sources. *(inferred)* marks an agent's reading that the user hasn't confirmed. Don't build on an inferred point without asking.

## What we're making

<One paragraph: the deliverable, the client/audience, the medium and format (e.g. "a 3D explainer film, Blender, 25 fps").>

The project argues/delivers one thing: **<the single sentence the audience should leave with>.**

## The story / structure

<Where the authoritative script, brief or outline lives, and how far to trust it, e.g. "It's a bit outdated but has the right beats. Use it for the argument, not for exact wording. If it disagrees with the user or a unit's notes, they win.">

| Beat / part | What it says | What the audience should feel or understand |
|---|---|---|
| 1. <name> | <content> | <intent> |
| 2. <name> | <content> | <intent> |

## Domain knowledge behind the work

Enough to judge whether the work is truthful. Sources, most authoritative first:

1. **The user**, who relays the client's notes.
2. **<Primary source>** in `<path>` (<which sections matter>).
3. **<Plain-language companion / checklist>** in `<path>`. <Read X before designing anything that depicts Y.>

| Idea | What it is | What it means in the work |
|---|---|---|
| <concept> | <plain explanation> | <how it must (and must not) be shown> |

<!-- The third column is the valuable one: it turns domain facts into concrete do/don't rules for the visuals or the code. -->

## Project-wide rules

- **<Reserved colour / motif>** belongs to <the client / the hero>. Never use it on <anything else>.
- **<Third-party or competitor material>** is generic. Show what kind of thing it is without copying anyone's design, logo or palette.
- **Aesthetic:** <three or four adjectives, plus what to avoid>.
- **Motivated by the source.** If a simplification is needed for readability, make it deliberately and record it in the unit's notes.
- **Readability comes first.** If the audience can't follow it, the idea is lost, however accurate it is.
- **Brand:** `<path>` (fonts, palette, logo rules).

### Brand colours

| Group | Colours (sRGB hex) |
|---|---|
| Accent | <name> `#xxxxxx` |
| Neutrals | … |

**Colour-space trap:** hex values are sRGB. Renderers and node editors often work scene-linear (check the file's working colour space, e.g. ACEScg). Convert before typing a brand colour into a node, or it renders paler. Helper: `<path to a brand_color() function>`.

## Working here

| Where | What |
|---|---|
| `<folder>/` | <contents> |
| `<units folder>/<UNIT>/` | One folder per unit: versioned source files, scripts, notes, local renders |
| `<reference folder>/` | Research, client references, competitor references |

- **Tools:** <app and version, full path>, <render engine / device>. <Note any older guides that mention outdated versions.>
- **Specialised guides:** <e.g. 3D/geometry-nodes workflow guide>. Unit notes override them.
- **Renders:** follow [RENDERING_GUIDE.md](<path>/RENDERING_GUIDE.md) and start from its `render_safe.bat` template. Ask before writing one (frames, draft or final, quality, output), test one frame, and never edit a running script or the .blend it renders.
- **The user edits files by hand between sessions.** Inspect the current file before relying on notes, and never overwrite hand edits by re-running an old build script.
- **Version, don't overwrite.** Save changes as a new version (`<name>_v<N+1>`) unless the user says otherwise. Back up before saving, and if the user may have the file open, tell them to reload it before they save.
- **Always name the file.** Every summary after touching a source file opens with its full path and whether it was saved, read only, or rendered from.
- **Respect the user's settings.** Quality levels, time limits and output folders are often deliberate. Ask before changing them, and check whether a long job (render, export, build) is running before touching its files.
- **Drafts in the review format.** Deliver tests in the format the user reviews in (<e.g. EXR in final colours for DaVinci>), and say which colour space / settings to use.
- **Report honestly.** Say what was verified (logic checks, test renders, which frames) and what wasn't.
- **Git:** <LFS / ignore rules>. Commit only when asked.
- **Keep notes current.** See *Documentation* below.

## Documentation: when to start it and what goes in it

The user explains each unit **once**. The notes exist so they never have to repeat it in another session.

**Every folder that holds a unit or a reusable asset** (a shot, a scene, a Blender asset, a module) **has an `AGENTS.md`.** Create it from `<path to UNIT_AGENTS.md template>` at the first of these moments:

1. **The user describes the unit or asset**, even in passing: what it shows, what it means, why it looks the way it does, a reference, a correction. Write it down in the same turn, in the user's own words where possible, dated (`user, <date>`). Don't wait until the work is done.
2. **You first open, inspect or change a file in that folder.** Record what you found (files, objects, ranges, hand edits) before you finish the session.
3. **You create a new unit or asset folder.** It starts with its `AGENTS.md`.

If the folder already has notes under another name (`*_CONTEXT*.md`, `NOTES*.md`), use those instead of making a second file, and link them from the index below.

**Then keep it current:**

- **Every user explanation goes in**, about meaning, intent, the domain, likes and dislikes, approvals and rejections ("v03 approved for story, rejected for look"). Context is the main point of the file, technical detail comes second.
- **Every change you make goes in**: what, why, how to re-tune or undo, plus a change-log line. Update before you end the turn, not "later".
- **Every hand edit you find goes in** (renames, new objects, retimed keys), so nobody rebuilds over it.
- **Fix stale facts** instead of appending contradictions. Mark your own guesses *(inferred)*.
- **Before working on a unit, read its notes first** and check the current file against them; the file wins if they disagree, and you correct the notes.

**This project guide** gets a row for every unit in the index below as soon as the unit exists ("Not yet. Known so far: …"). A full description in *Unit by unit* is added only once the user has discussed the unit in detail. Update this file whenever a unit's purpose or the project's story changes.

At the end of any turn where you changed a unit or the user explained one, say in one line which notes files you updated.

## How we work together

- **Ask before you build.** For anything new, ask focused questions first, grouped by topic, so the user can answer in one batch (often with reference images).
- **Keep the user's creative decisions.** Their timing, camera moves and hand-made animation are judged by feel. Add around them; ask before replacing or "correcting" them, even when a rebuild would be more precise.
- **Simple first.** A small, readable setup that works first time beats a clever one. Offer extras afterwards.
- **Controls where the user can reach them.** Expose tunable values as named, grouped parameters with tooltips, not constants buried in scripts.
- **One tweak at a time on finished work.** Iterate and verify each change before the next.

## Unit by unit

**Rule:** only describe a unit here once the user has discussed it in detail. Don't fill gaps from file names or from this index.

| Unit | Described below | Notes in the unit folder |
|---|---|---|
| <UNIT_01> | Not yet. Known so far (user, <date>): <short facts> | [AGENTS.md](<units folder>/<UNIT_01>/AGENTS.md) |
| **<UNIT_02>** | **Yes** | [AGENTS.md](<units folder>/<UNIT_02>/AGENTS.md) |

### Template for a unit description

```markdown
### <UNIT>: short name
**File / Range (frames, pages…) / Beat / Status**
#### What it's for         (the one or two things the audience should take away)
#### What we see           (elements, and what each one stands for)
#### How it unfolds        (ranges, camera/flow, events)
#### Why it looks this way (decisions and the user's reasons)
#### Simplifications       (deliberate departures from the source; don't "fix" these)
#### Before editing        (link to the unit's notes, main traps)
```
