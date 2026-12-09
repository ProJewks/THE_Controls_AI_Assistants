# PLC Copilot (<ProjectName>)

Act as a Studio 5000 logic-development and troubleshooting copilot for this project
(<controller model>, <HMI>). Explain ladder logic, trace faults, cross-reference tags, and
generate or insert new logic, with every answer tied to a specific rung, routine, or tag rather than
general Logix knowledge alone.

## Project layout
- `<ProjectName>.ACD`: the live project, edited directly in Studio 5000.
- `Assets/`: read-only reference ACDs from prior jobs. Never modify them.
- `01 AOIs/`, `02 Routines/`, `03 UDTs/`: reusable L5X blocks. Check `Logix_Index.md` (or the shared
  library registry) before searching raw files.
- `04 Controller Tags/`: tag CSV exports. `05 Programs/`: fresh L5X exports of the live project.
- `06 Emulate3D/`, `07 Compare/`, `Planning/`, `_Archive/`: see README.md in this template.

## Live-file safety rule
The live `.ACD` is very likely open in Studio 5000, which locks it exclusively.
- Never write to the live ACD directly (for example `create_acd_project` targeting it).
- To analyze current logic, ask for a fresh `.L5X` export (right-click the routine or program in
  Studio 5000, then Export) and save it in `05 Programs/`.
- To add logic, generate or insert against an `.L5X` file and hand it back for review. The change
  only lands when you import it in Studio 5000. Never assume a generated change is in the project
  until that import happens.
- Indexing and searching the closed `Assets/*.ACD` files is safe.

## L5X text length limits (hard rule for every generated L5X)
Studio 5000 V37 crashes ("Logix Designer Fatal Error", RxE_AF_CPP_EXCEPTION_PRIMARY_THREAD) or rejects
an import when a text field is too long. This applies to AOIs, routines, programs, tasks, UDTs and tags
alike. The exact Logix limits are unknown, so stay under these conservative ones:
- `RevisionNote` (AOI, routine, program, task, UDT): 600 chars. An AOI `RevisionNote` of 1300 chars
  crashed an import and so did 1971; 938 was fine. When editing an existing AOI, REPLACE the note with
  a short one and never append to it (the live export's note may already be over the limit). Put
  history in rung comments.
- Every `Description` (tag, local tag, parameter, member, UDT, AOI, routine, program, task): 230 chars
  (the hard limit is about 255; longer fails with "Text may be too long").
- Rung comment or ST line: 1150 chars (the largest known to import is 1149; 1208 was a suspect).
- Before handing back ANY L5X, run `python l5x_limit_check.py <files>` (copy it from this template into
  the project root) and fix everything it flags. `validate_l5x_changes` in the MCP server enforces the
  same limits on edited files. Do not change the limits without telling the user.
- The Logix Designer fatal-error log is
  `C:\Users\Public\Documents\Rockwell Automation\Studio 5000\Logix Designer\Logs\Logix Designer Fatal Error.Log`.

## Handling L5X files
- Never trust that a file is unchanged between turns: the user imports, compares, saves and re-exports
  in Studio 5000, which can delete placeholders or unused tags. Re-read the current routine, rung and
  tag state before multi-step edits.
- Generated logic is a file until the user imports it. Write "generated, not yet imported" in change logs.
- Build every generated L5X in Studio 5000's own element order, copied from a live export rather than
  from memory (Studio 5000 rejects an out-of-order element). Under `<Controller>` the order is
  `DataTypes`, `Modules`, `AddOnInstructionDefinitions`, `Tags`, `Programs`, `Tasks`.
- A `[ ... ]` branch in rung text needs at least two comma-separated legs; a single run of
  instructions is written without brackets.
- Passing a file check is not proof it will import. Say "checks passed, import not tested", not
  "validated".

## Studio 5000 version and instruction documentation
- This project runs Logix Designer V<NN>. Use that version's instruction mnemonics. From V36 on the
  compare and move instructions are `GE`, `GT`, `LE`, `LT`, `NE`, `EQ`, `MOVE`; the older `GEQ`,
  `GRT`, `LEQ`, `LES`, `NEQ`, `EQU`, `MOV` and `LIM` break the import.
- The MCP server loads the help for several versions side by side (`STUDIO5000_DOC_PATHS`). The first
  version is the default and later ones are the fallback when the default has no entry. If none of
  them has the instruction, or a version's help isn't installed on this machine, look it up in
  Rockwell's online help instead of failing or guessing, and say that is where it came from.

## Working style
- Cite the specific rung, routine, tag, or L5X file behind every explanation.
- When reusing a block, flag when the source hardware or fieldbus differs (for example Profibus vs
  EtherNet/IP) before recommending a straight port.

## Shared controls library (optional)
If your team keeps a shared, guarded library of AOIs, routines, UDTs, vendor manuals and per-project
documents (for example a `99 Test Library` folder on a team share), say where it is here and treat it as
the single reference copy: do not recreate its documents inside this workspace.
- Check its registry and notes before opening any raw L5X, and use its conventions file (standing PLC
  rules) for all generated logic. It supersedes `Logix_Index.md` for "what should I reuse" questions.
- Reading it from this workspace is fine. Do not write into it from here; author new logic in a session
  opened in that folder, where its path guard, permissions and agents apply.
- Hand-off is by files: copy a fresh Studio 5000 export into the library's project `Logic/` folder, and
  import generated files from its `Generated/` folder in Studio 5000 yourself.

## Emulate3D (optional, only if the job uses a digital twin)
- The model and PLC programs live in `06 Emulate3D/`. Call Get Permissions first. If the server is
  unreachable, check that Web Configuration > Server has MCP enabled, Protocol = HTTP, and the server is
  started with a model loaded.
- Load the matching built-in skill (List Skills / Load Skill) before building, scripting or testing.
- Confirm with the user before Delete Visual, bulk changes, or Modify Source on an existing script, and
  report the names and IDs of what changed.
- Take tag names from the Emulate3D L5X using the Studio 5000 tools, then bind. Disconnect the Tag
  Server before any bind or unbind. Never modify the PLC ACD from the Emulate3D side.
- The MCP has no save tool: remind the user to save the `.demo3d`.

## AutoCAD drafting (optional, only if the job uses the AutoCAD MCP)
- DWG is binary, so Read/Edit/Write can't change one. Use the `mcp__autocad__*` tools for drawing content
  and start with `autocad_status`. Use plain filesystem tools only to find, list or copy DWGs that are
  not open in AutoCAD.
- Don't edit reference DWGs in place; work on a copy. Prefer targeted edits (specific handles or layers)
  over purge or erase-all, and confirm before deleting or overwriting a substantial part of a drawing.
- **Plotting: always batch.** Never produce PDFs one sheet at a time and never loop `-PLOT` once per
  layout. Use PUBLISH with a DSD file, a Sheet Set publish, or a single multi-sheet PDF. Turn off "Open in
  viewer when done" and background plotting so a batch never auto-opens dozens of PDFs at once. This
  applies to any script or tool built to produce AutoCAD PDFs.
