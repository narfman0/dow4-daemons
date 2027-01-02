# Buildings

Own design, scripted for the building kit of dow4-factions (`tools/remake`, read its GUIDE.md). One recipe per building, `common_daemons.py` holds colours and shared parts.

1. Copy the recipes to `out/remake/` (git-ignored) and run `tools/remake/stage.sh <this repo>/out/remake/<model>.py final` from a dow4-factions checkout: builds the model and draws it going up, at work and open.
2. `tools/pack_models.py`, `tools/pack_paint.py`.
3. `tools/remake/stage_tables.py <pack repo>` writes `"stages"` in `pack/mapping.json` and the `"work"` effects in `pack/effects.json` from `points.json` here.

The clips `build`, `work`, `make`, `study` and `door` are made with `tools/remake/staged.py`; what they do in the game: dow4-factions `docs/building-doors.md`.
