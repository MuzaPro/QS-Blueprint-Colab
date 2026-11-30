<!--
TEMPLATE: per-unit notes (one per shot / scene / asset / module), saved as <unit folder>/AGENTS.md.
The project guide says WHY; this file says HOW, plus everything the user has said about this unit.
Create it the first time the user describes the unit or an agent touches its files (see "Documentation"
in the project AGENTS.md). A new file may be mostly empty: fill "The unit" and "Meaning" from the
user's words first, the technical sections as they become known. Replace <placeholders>, delete unused sections and these comments.
-->

# <UNIT>: notes for agents

Last updated: <YYYY-MM-DD>. For the project's story and this unit's role in it, read the [project guide](../../AGENTS.md) first. Read this before touching any <UNIT> file or script. **Keep it updated:** when you change the unit, add what you did, why, and how to undo or re-tune it.

## The unit

- **What it shows / does:** <short description, naming the real object/file names in `code`>.
- **Status:** <in progress / under review / approved / final render under way>.
- **Rules specific to this unit:** <e.g. colour restrictions, what must stay untouched>.

## Meaning and domain context

Record here what the user explains, so the work stays truthful. Statements marked *(inferred)* are agent guesses the user hasn't confirmed.

- <fact> (user, <date>)

## The user's verdicts

<Approvals, rejections and preferences, so the next session knows where things stand.>

- <date>, v<N>: <e.g. "story approved, look too crisp">

## Files

| File | What it is |
|---|---|
| `<name>_v<N>.<ext>` | **Current.** <built from vN-1 by `<script>`; hand-edited by the user on <date>> |
| `<name>_v<N-1>.<ext>` | <previous version, kept for reference> |
| `<build script>` | Builds vN from vN-1. **Don't re-run over hand edits.** |
| `<render script>` | <what it renders, where, with which settings> |

## Hand edits by the user

<Renames, new objects, retimed keys found in the file that no script made. Note them so nobody rebuilds over them.>

## Facts

| Item | Value |
|---|---|
| Range | <frames / length / fps> |
| Colour space | <e.g. ACEScg working space> |
| Axes / units | <conventions> |
| Key objects | `<name>`: <role> |

## Timeline

| Range | What happens | Driven by |
|---|---|---|
| <a–b> | <event> | <keys / driver / bake> |

## Systems

<!-- One subsection per feature an agent added or changed. Keep the same shape so they're quick to scan. -->

### <Feature> (added in v<N>)

- **What:** <objects, node groups, materials>
- **Why:** <the user's request or reason>
- **Controls:** <where to tune it, which parameters>
- **Depends on / bakes:** <what must be re-run if X changes>
- **Undo:** <how to remove or revert it>

## Simplifications

Deliberate departures from the source. Don't "fix" them.

- <simplification> (user, <date>)

## Traps

- <thing that looks like a bug but isn't, or a step that silently breaks something>

## Test render recipe

```
<exact command, frames to check, output folder, format>
```

## Change log

| Date | Version | Change | By |
|---|---|---|---|
| <YYYY-MM-DD> | v<N> | <what and why> | <user / agent> |
