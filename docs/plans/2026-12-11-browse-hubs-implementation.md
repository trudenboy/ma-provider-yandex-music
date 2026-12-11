# Browse hubs implementation plan (2026-12-11)

Spec: [`specs/done/0005-personal-waves-and-catalog.md`](../specs/done/0005-personal-waves-and-catalog.md)

Status: implemented on `feat/browse-hubs`; all acceptance criteria and tests are in place.
This plan and the spec live on the parked branch
`docs/spec-0005-final`; `dev` stays clean.

## Final decisions

- Root: **My Waves**, **Music Catalog**, **Collection**, **Pinned**,
  **Listening History**. The old root folders are hidden but their paths keep
  working permanently.
- My Waves: dynamic My Wave playlist, Personal Waves, Wave Modes, My Presets
  (only when configured).
- Music Catalog: Chart, New Releases, Picks, Mixes, Featured Waves,
  AI Wave Sets, Radio Stations.
- New hubs are a parallel path tree (`my_waves_hub/...`, `catalog/...`).
  Legacy paths keep the old handlers and old child paths.
- Personal cards use the dashboard name (`station.name` → `rup_title` → tag),
  keep the station ID/image, and start exactly that station.
- Chart is a playable folder (≤ 20 tracks); New Releases is non-playable
  (≤ 20 albums); both stay in Discover.
- Caches: dashboard 600 s; Chart/New Releases/Featured/AI 3600 s. No manual
  refresh.
- No "unsupported personal station" branch; that concern belongs to #353.
- Labels: My Waves, Music Catalog, Personal Waves, Radio Stations; Russian
  arrives through the translation-key pipeline.

## Work breakdown

1. **Spec and plan.** Update the spec with the final decisions (done on this
   branch). In the implementation PR move it to `specs/done/0005-...`.
2. **Constants.** Add `MY_WAVES_HUB_FOLDER_ID = "my_waves_hub"` and
   `CATALOG_FOLDER_ID = "catalog"` to `provider/constants.py`. Reuse existing
   child IDs.
3. **Strings.** Add `media.folder.my_waves_hub`, `media.folder.catalog`,
   `media.folder.chart`, `media.folder.new_releases`; rename the display names
   of `my_waves` and `radio`.
4. **Root builder.** Replace the current root list with the five items in the
   agreed order. Keep the old route handlers registered but stop listing them.
5. **Hub routing.** Add two routes in `_BrowseRouter` before the direct/library
   fallback. Add a new-to-legacy prefix map and a `_browse_hub` handler that:
   - maps the new path prefix to the legacy prefix;
   - dispatches the legacy path through the existing router handlers;
   - rewrites `BrowseFolder.path` from the legacy prefix to the new prefix;
   - leaves tracks/albums/playlists untouched.
6. **Chart and New Releases.** Add browse handlers that return the items of
   `_get_chart_recommendations()` / `_get_new_releases_recommendations()`, or
   `[]` when the builder returns `None`. Mark Chart playable and New Releases
   non-playable in the Catalog listing.
7. **Personal cards.** In `_browse_my_waves_stations`, remove the
   `get_wave_stations` name map and use the dashboard title with `rup_title`
   and tag fallbacks. Keep the full station ID in `item_id` and path.
8. **Tests.** Add the four test modules below; update the root assertion in
   `test_my_wave.py` (browse the My Waves hub, keep the dynamic-playlist
   intent) and extend `test_browse_router.py`. Do not weaken or delete existing
   My Wave/recommendation assertions.
9. **Docs and changelog.** Update `docs/features/browse.md`; add the next
   version block to `CHANGELOG.md` with the user-visible navigation change.
   Do not touch `VERSION`.
10. **Validation and PR.** `uv run pytest`, `uv run pre-commit run --all-files`
    (mypy locally may need the workspace layout documented in
    `docs/development.md`), then one `feat:` PR to `dev`. CI must be green.

## New-to-legacy path map

| New path prefix | Legacy path prefix | Handler |
| --- | --- | --- |
| `catalog/picks` | `picks` | `_browse_picks` |
| `catalog/mixes` | `mixes` | `_browse_mixes` |
| `catalog/featured_waves` | `waves_landing` | `_browse_waves_landing` |
| `catalog/ai_sets` | `my_waves_set` | `_browse_vibe_sets` |
| `catalog/radio` | `radio` | `_browse_waves` |
| `my_waves_hub/personal` | `radio/my_waves` | `_browse_my_waves_stations` |
| `my_waves_hub/modes` | `my_wave_modes` | wave-modes route |
| `my_waves_hub/presets` | `my_wave_presets` | user-presets route |
| `catalog/chart` | — | chart builder |
| `catalog/new_releases` | — | new-releases builder |

## Legacy aliases that must keep working

`for_you`, `picks`, `mixes`, `radio`, `waves`, `radio/my_waves`,
`waves/my_waves`, `waves_landing`, `radio/waves_landing`, `my_wave_modes`,
`my_wave_presets`, `my_waves_set`.

Note: the actual personal path is `radio/my_waves` (or `waves/my_waves`), not
`radio/waves/my_waves`; Featured Waves is `waves_landing` or
`radio/waves_landing`.

## Test matrix

- `tests/test_browse_hubs.py`: root order/composition; absence of old root
  folders; hub child order; conditional My Presets; static children with empty
  API responses.
- `tests/test_browse_hub_paths.py`: every new route; new→legacy delegation;
  `BrowseFolder.path` rewriting including `/next`; legacy routes unchanged.
- `tests/test_browse_personal_waves.py`: dashboard name precedence; fallbacks;
  station ID/image/playability; exact station start; no My Wave substitution;
  empty dashboard.
- `tests/test_browse_catalog.py`: Chart playable/20 tracks; New Releases
  non-playable/20 albums; both still in `get_recommendations`; `None` → `[]`.
- Existing: `test_my_wave.py` root assertion moves to the hub; keep dynamic
  playlist behavior; `test_recommendations.py` unchanged;
  `test_browse_router.py` gains new-route cases.

## Edge cases and risks

- **Path rewrite scope:** only `BrowseFolder` has a browse path. Do not mutate
  track/album/playlist items; their pages come from the media item, not the
  browse tree.
- **Pagination:** `Load more`/`next` children are `BrowseFolder`s; rewriting
  must keep the `/next` suffix and stay inside the new tree.
- **Legacy parity:** old routes must never receive rewritten items; a bookmark
  opened at `radio/my_waves` must still show legacy paths.
- **Empty APIs:** dashboard, Featured and AI sets may return `None`/`[]`;
  hub listing stays static and an opened folder returns `[]` instead of
  failing the root.
- **Root cost:** root build must not call dashboard/landing/chart/releases.
- **Personal names:** dashboard names may repeat; IDs and images keep cards
  distinguishable. Do not reintroduce the generic name map.
- **Chart/New Releases:** reuse the cached recommendation builders; do not
  add a second fetch path or a new cache.
- **Localization:** add English source strings only; other locales use the
  existing translation pipeline.
- **Spec/implementation drift:** if an implementation detail changes an
  acceptance criterion, update the spec in the same PR.

## PR and definition of done

One `feat:` PR to `dev` with the spec moved to `specs/done/`, the changelog
entry, the implementation and the tests. `VERSION` stays maintainer-owned.
Done when:

- all ten acceptance criteria in the spec are covered by tests or a documented
  manual check;
- the full suite, Ruff, mypy and pre-commit are green in CI;
- `docs/features/browse.md` matches the new tree;
- the old bookmarks listed above still open their old content;
- Back from a station card stays inside the new tree.
