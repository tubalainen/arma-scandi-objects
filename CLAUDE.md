# SkandinaviskaObjekt: an Arma Reforger mod

This project is built with the Workbench harness at `..\workbench-api-baseline`
(git: arma-tools-harness). That path is relative to this folder, so every command here runs from
the project root. If the harness sits somewhere else on this machine, replace `..\workbench-api-baseline`
throughout this file with where it is. The harness is the knowledge and the tools; this folder is the project.

**Before any Workbench work, read `..\workbench-api-baseline\START-HERE.md` and do what it says**: check the
machine, read the harness README in full, then the document for the kind of task. Its rules are
not negotiable here either (no crash-reporter or login switches, publish only on the user's
go-ahead for that release, kill only the PID you started, look names up instead of recalling them,
prove each step on disk or in the log).

## Layout

| Path | What it is |
|---|---|
| `mod\SkandinaviskaObjekt\` | **The mod.** `addon.gproj` (ID `SkandinaviskaObjekt`, GUID `4011137F1A614505`) and everything that ships. Workbench packs every file in it: nothing else goes here. |
| `mod\SkandinaviskaObjekt\Scripts\Game\SkandinaviskaObjekt\` | The mod's scripts. `SkandinaviskaObjekt_Hello.c` is the starter; replace it. |
| `.tmp\` | Scratch: packed builds, downloaded Workshop addons, copies of projects, pictures. Not in git. |
| `.wbb\` | Wrapper projects, profiles and logs the harness tools write. Not in git. |
| `NOTES.md` | What this project has established: decisions, measured facts, open questions. |

Run every command from this folder (the project root), so `.wbb\` lands here and not in the mod.
The mod's own log lines start with `[SkandinaviskaObjekt]`; plugins and arguments use the prefix `SkandinaviskaObjekt_` / `-SkandinaviskaObjekt`.

## The mod loop

```powershell
python "..\workbench-api-baseline\tools\wb.py" check --project mod\SkandinaviskaObjekt
```

```powershell
python "..\workbench-api-baseline\tools\wb.py" pack mod\SkandinaviskaObjekt work\packed\SkandinaviskaObjekt
```

```powershell
python "..\workbench-api-baseline\tools\serve_test.py" work\packed\SkandinaviskaObjekt --world "worlds/GameMaster/GM_Arland.ent" --tag "[SkandinaviskaObjekt]"
```

`serve_test.py` starts a dedicated server listening on all interfaces, UDP 2001, for about half a
minute: say so to the user before the first run.

Other tools, all in `..\workbench-api-baseline\tools\`: `doxgrep.py` (script API), `rdb.py` (resource paths and
GUIDs), `pak.py` (the game's own source and files), `fetch_addon.py` (Workshop addons into
`.tmp\`), `capture.py` (a picture of a world), `import_asset.py` (FBX models, textures and materials, no
dialog), `wb.py run` (a plugin inside Workbench, with
`--project mod\SkandinaviskaObjekt`). Plugin templates are in `..\workbench-api-baseline\templates\plugins\`.

## Where learnings go

- About **this mod**: `NOTES.md` here.
- About **Workbench, the tools or the API** (anything the next project would also need): the
  matching document in the harness, with its status tag and the Tools version (committed in the harness
  if it is a git clone; if it was unpacked from a zip, tell the user what was added). That is how the next project starts further along.
