# tools/ — offline ownership-mask and save validator (TASK-003)

Pure-Python (3.8+, standard library only) checks of RFC-001's W/P/T/U ownership
masks and split-save model. Offline only: no Shipwright/SoH code, no game
integration, no builds. It never writes to a save file you give it.

## Run it

```
python3 tools/run_validator.py                   # synthetic fixtures only
python3 tools/run_validator.py --saves DIR       # also real vanilla saves (*.sav / *.json in DIR)
python3 tools/run_validator.py --json out.json   # machine-readable results
python3 -m unittest discover -s tools/tests -v   # unit + negative/mutation tests
```

**Supported file types.** `Split()` accepts only a top-level integer `fileType` of `0` (vanilla), or a missing `fileType` (the pinned loader treats it as vanilla). Rando (1), preset (2), spoiler (3), speedrun (4) and any other or non-integer value raise `UnsupportedFileTypeError`, as does a missing `fileType` combined with a `randomizer` section (ambiguous; the pinned startup scan infers rando-ness there). `isMasterQuest` is never used on its own to classify a file: speedrun-master saves also write `isMasterQuest: true`. In `--saves` runs an unsupported file is reported `NOT RUN` with "refusal verified" (and `FAIL` if it would have been split). Enum values are from the pinned Shipwright source (`soh/soh/util.h`, commit ad4168a).

Real-save runs pass no explicit quest to `Split()`: the campaign quest is derived from the save's `isMasterQuest` (`mq` if exactly `true`, else `vanilla`). If two saves' quests differ, P5 is reported `NOT RUN` (only a `QuestMismatchError` raised by `ReplaceWorld()` counts as the verified refusal; both `Split()` inputs are built first, and a failed `Split()` or any other error is a FAIL, never NOT RUN; world replace itself is not exercised). No real Master Quest save has been tested yet; MQ detection is covered only by unit tests on synthetic data.

`--saves` reads **copies**: each file is copied to a scratch directory first, and
the originals are hashed before and after (the run prints
`original save files unchanged: True`). Give it copies of legacy vanilla saves
(one `sections.base` container, e.g. `file1.sav`); rando or already-split files
are reported NOT RUN.

## Reading the results

Each line is `property  status  subject  detail`. Status is `PASS`, `FAIL` or
`NOT RUN`; the exit code is 1 only if something FAILs. **Synthetic fixtures are
labeled and do not count as real-save P2/P8 evidence** (RFC-001 s6). The
`REAL` block shows `NOT RUN` for every property until real saves are supplied;
P5 also needs two real saves.

| Property | Meaning |
|---|---|
| P1 | mask table total and disjoint (W, P, T never overlap; U = the rest) |
| P2 | `Recombine(Split(x)) == x` |
| P3 | `Split(Recombine(Split(x))) == Split(x)` |
| P4 | every non-W/P bit is preserved in `player.local`; world holds only W |
| P5 | `ReplaceWorld` changes only W bits; player/local byte-identical |
| P6 | applying world/player/transient/unresolved in any order gives one image |
| P7 | non-`base` sections unchanged, including key order |
| P8 | crash/corruption model: load gives the old or new image, never a partial one |
| P9 | metadata derived from the split file equals that from the original |
| P10 | unknown/mismatched `maskVersion`/`schemaVersion` is refused; file untouched; no `.prev` fallback |

`P1+` lines are golden checks of D-030/D-031/D-032 (e.g. Water Temple `swch`
0x1C–0x1E = W only, all `clear` = U, `infTable[26]` = W, claim-less chest/collect = U).
P8 is a scratch-directory model: it does **not** prove power-loss durability (RFC-001 s5.9).

## Layout

- `ootsplit/data/mask_table_v1.json` — the allow-list (W/P/T) with status and evidence per entry; everything unlisted is U.
- `ootsplit/data/claim_list_v1.json` — owner-approved individual claims only. No chest/collect location is active yet; unclassified, shop, scrub, trade, chest-game, carpenter-key, randomizer and mechanism-coupled locations stay U. Gold Skulltulas are kept separate (D-018, D-027–D-029).
- `ootsplit/masks.py` — loader and P1 check. `ootsplit/splitlib.py` — `Split`, `Recombine`, `ReplaceWorld` (pure). `ootsplit/store.py` — write/recovery model. `ootsplit/validator.py` — P1–P10. `ootsplit/fixtures.py` — synthetic fixtures.

## Using the library

```python
from ootsplit.masks import MaskTable
from ootsplit import splitlib as S
mt = MaskTable.load()
split = S.Split(container, mt, campaign_id="c", created_at=0, player_id="p", updated_at=0)
legacy = S.Recombine(split, mt)
moved  = S.ReplaceWorld(split, other_split, mt, join=True)   # world section only
```

`container` is the parsed save JSON (`{"sections": {"base": {"version", "data"}, ...}}`).
Functions return new objects and never mutate their inputs.

## Reclassifying a bit

Edit the JSON, bump `maskVersion` (new immutable table) and re-run. A W entry must
be Traced, Named or Approved; Provisional W is rejected at load.
