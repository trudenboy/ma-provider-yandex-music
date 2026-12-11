---
id: "0005"
title: "Add My Waves and Music Catalog browse hubs"
size: L
status: inprogress
priority: P2
effort_minutes: 180
feature_id: BROWSE
---

## Problem Statement

The root browse tree mixes three different things that Yandex serves from
different sources: the personal My Wave, the account's current personal wave
suggestions, and the shared catalog of genre/mood/activity/editorial
collections. A user cannot tell from the navigation which cards are personal,
which are editorial, and which one is the endless My Wave. The personal cards
also lose their own names: the dashboard returns titles such as a personalized
wave name, but browse replaces them with the generic non-personalized station
name ("Rock", "Chill") and can therefore show several indistinguishable cards.
Chart and New Releases are only available as Discover recommendation rows, not
from browse, so the catalog surface is incomplete. Pinned bookmarks to the
existing browse paths must keep working.

## Solution Summary

Add two explicit hubs to the provider root: **My Waves** (the My Wave playlist,
the account's personal wave suggestions, wave modes and saved presets) and
**Music Catalog** (Chart, New Releases, picks, seasonal mixes, featured waves,
AI wave sets and the full rotor station catalog). The root then lists five
items: My Waves, Music Catalog, Collection, Pinned and Listening History.

The new hubs form a parallel browse tree with their own paths
(`my_waves_hub/...`, `catalog/...`). A hub handler translates the new path into
the existing legacy path for data retrieval, then rewrites the browse paths of
the returned folders back to the new prefix, so navigation and Back stay inside
the new tree. Legacy paths keep their existing handlers and existing child
paths, so stored bookmarks resolve exactly as before.

Personal cards keep the title, image and station ID returned by the dashboard;
the generic rotor name is used only when both dashboard title fields are empty.
A personal card starts its exact station and is never replaced by ordinary My
Wave. Chart is a playable folder of up to 20 tracks; New Releases is a
non-playable folder of up to 20 albums; both remain available in Discover.
No manual refresh is added: the existing 10-minute dashboard cache and 1-hour
catalog caches are the refresh mechanism.

## Acceptance Criteria

1. The provider root lists exactly five items in this order: **My Waves**,
   **Music Catalog**, **Collection**, **Pinned**, **Listening History**. The
   former root folders (`Wave Modes`, `My Presets`, `For You`, `Radio`,
   `AI Wave Sets`) are not listed, and the My Wave playlist is not a direct
   root item.
2. My Waves lists, in order: the dynamic My Wave playlist, **Personal Waves**,
   **Wave Modes** and **My Presets**; My Presets appears only when at least one
   preset is configured. The My Wave playlist stays dynamic (`is_dynamic`).
3. Music Catalog lists, in order: **Chart**, **New Releases**, **Picks**,
   **Mixes**, **Featured Waves**, **AI Wave Sets**, **Radio Stations**. Picks,
   Mixes and radio categories with no API data stay hidden as today.
4. Chart is a playable folder whose browse returns up to 20 parsed tracks.
   New Releases is a non-playable folder whose browse returns up to 20 parsed
   albums. Both are built by the existing cached recommendation builders, stay
   available in Discover, and return an empty list when the API returns
   nothing.
5. Personal cards use the dashboard `station.name`, then `rup_title`, then the
   rotor tag; a non-empty dashboard title is never replaced by the generic
   rotor station name. The card keeps the dashboard station ID and image, and
   starting it opens exactly that station. Ordinary My Wave is never started
   in its place.
6. Browsing a hub child uses the new path tree: for example,
   `catalog/picks/mood` returns the same items as legacy `picks/mood` but the
   returned folders carry `catalog/picks/...` paths, and `/next` pagination
   paths are rewritten too. `my_waves_hub/personal/<station_id>` starts the
   same station as `radio/my_waves/<station_id>`. Back and deeper navigation
   stay inside the new tree.
7. Every legacy path keeps resolving through its existing handler and keeps
   returning its existing child paths: `for_you`, `picks`, `mixes`,
   `radio`/`waves`, `radio/my_waves`/`waves/my_waves`,
   `waves_landing`/`radio/waves_landing`, `my_wave_modes`,
   `my_wave_presets` and `my_waves_set`. A legacy bookmark is never redirected
   into the new tree.
8. Hub children are static; only My Presets is conditional. Building the root
   makes no new API calls. An empty dashboard or empty Featured Waves response
   leaves an empty folder instead of hiding it or failing the root.
9. Caches stay: dashboard stations 600 seconds; Chart, New Releases, Featured
   Waves and AI wave sets 3600 seconds. No manual refresh control, new config
   key, database row or other persisted state is introduced.
10. Tests cover the root and hub composition, new and legacy paths, path
    rewriting, personal names and station start, Chart/New Releases and empty
    API responses. Existing My Wave and recommendation expectations keep
    their meaning. Ruff, mypy and pre-commit pass, and `docs/features/browse.md`
    describes the new tree.

## Test Plan

- `tests/test_browse_hubs.py`: root order and composition; absence of the old
  root folders; My Waves and Music Catalog child order; conditional My Presets;
  static children with an empty dashboard/landing response.
- `tests/test_browse_hub_paths.py`: new routes for Picks, Mixes, Featured
  Waves, AI Wave Sets, Radio, Personal Waves, Wave Modes and My Presets;
  new-to-legacy delegation; `BrowseFolder.path` rewriting (including `/next`);
  legacy paths return unchanged items and child paths.
- `tests/test_browse_personal_waves.py`: dashboard name wins over the rotor
  name; `rup_title` and tag fallbacks; station ID, image and playability;
  starting a card uses the exact station ID and never the My Wave station;
  empty dashboard returns an empty folder.
- `tests/test_browse_catalog.py`: Chart is playable and returns at most 20
  tracks; New Releases is non-playable and returns at most 20 albums; both
  remain in `get_recommendations`; `None` from the API yields an empty list.
- Update `tests/test_my_wave.py` so the root assertion moves to the My Waves
  hub while the dynamic-playlist intent is preserved; extend
  `tests/test_browse_router.py` for the new routes; leave
  `tests/test_recommendations.py` expectations intact.
- Manual: open the root, both hubs, play Chart, open an old `radio/my_waves`
  bookmark, and navigate Back from a station card inside the new tree.

## Sequence Diagram

```mermaid
sequenceDiagram
    participant MA as Music Assistant
    participant R as BrowseRouter
    participant H as Hub handler
    participant P as YandexMusicProvider
    participant API as Yandex API

    MA->>R: browse(provider://catalog/picks/mood)
    R->>H: _browse_catalog(path)
    H->>H: map catalog/picks -> picks
    H->>P: legacy Picks handler with legacy path
    P->>API: landing tags (cached)
    API-->>P: tag playlists
    P-->>H: folders with picks/mood/... paths
    H->>H: rewrite BrowseFolder paths to catalog/picks/mood/...
    H-->>MA: new-tree items

    MA->>R: browse(provider://my_waves_hub/personal)
    R->>H: _browse_my_waves_hub(path)
    H->>P: dashboard stations (cached 10 min)
    P-->>H: station_id, dashboard title, image
    H->>H: rewrite paths to my_waves_hub/personal/...
    H-->>MA: cards with dashboard titles

    MA->>R: browse(provider://radio/my_waves) (legacy)
    R->>P: legacy waves handler
    P-->>MA: legacy cards and legacy paths
```

## Data Model

Root and hub folder IDs (existing IDs are reused for children):

| Context | Item ID | Path | Notes |
| --- | --- | --- | --- |
| Root | `my_waves_hub` | `my_waves_hub` | new, non-playable |
| Root | `catalog` | `catalog` | new, non-playable |
| My Waves | `my_wave` | playlist item | dynamic, no browse path |
| My Waves | `my_waves` | `my_waves_hub/personal` | dashboard stations |
| My Waves | `my_wave_modes` | `my_waves_hub/modes` | existing handler |
| My Waves | `my_wave_presets` | `my_waves_hub/presets` | conditional |
| Catalog | `chart` | `catalog/chart` | new, playable |
| Catalog | `new_releases` | `catalog/new_releases` | new, non-playable |
| Catalog | `picks` | `catalog/picks` | existing handler |
| Catalog | `mixes` | `catalog/mixes` | existing handler |
| Catalog | `waves_landing` | `catalog/featured_waves` | existing handler |
| Catalog | `my_waves_set` | `catalog/ai_sets` | existing handler |
| Catalog | `radio` | `catalog/radio` | existing handler |

New-to-legacy map used by the hub handlers:

| New path prefix | Legacy path prefix |
| --- | --- |
| `catalog/picks` | `picks` |
| `catalog/mixes` | `mixes` |
| `catalog/featured_waves` | `waves_landing` |
| `catalog/ai_sets` | `my_waves_set` |
| `catalog/radio` | `radio` |
| `my_waves_hub/personal` | `radio/my_waves` |
| `my_waves_hub/modes` | `my_wave_modes` |
| `my_waves_hub/presets` | `my_wave_presets` |

`catalog/chart` and `catalog/new_releases` have no legacy browse path; they
call the recommendation builders directly.

Legacy aliases retained unchanged (hidden from the root, still routable):

| Legacy path | Handler |
| --- | --- |
| `for_you` | Picks/Mixes overview |
| `picks` | Picks |
| `mixes` | Mixes |
| `radio`, `waves` | Rotor station catalog |
| `radio/my_waves`, `waves/my_waves` | Personal stations |
| `waves_landing`, `radio/waves_landing` | Featured Waves |
| `my_wave_modes` | Wave modes |
| `my_wave_presets` | Saved presets |
| `my_waves_set` | AI wave sets |

Path rewrite contract: after delegating to the legacy handler, every returned
`BrowseFolder` whose `path` starts with the legacy prefix gets that prefix
replaced by the new prefix. Tracks, albums and playlists have no browse path
and are returned unchanged. Load-more/`next` folders are `BrowseFolder`s and
are rewritten as well. Legacy routes never receive rewritten items.

Personal station item: `item_id` and browse path use the full dashboard
`station_id` (e.g. `genre:rock`); `name` is the dashboard title with
`rup_title`/tag fallbacks; `image` is the dashboard image; `is_playable` is
true. The non-personalized `rotor/stations/list` name map is removed from this
path.

Chart item: a `BrowseFolder` with `is_playable=True`; browsing returns the
tracks of the existing `_get_chart_recommendations()` folder (maximum 20).
New Releases: a `BrowseFolder` with `is_playable=False`; browsing returns the
albums of `_get_new_releases_recommendations()` (maximum 20).

Caches: dashboard stations `@use_cache(600, allow_expired_cache=True)`; Chart,
New Releases, Featured Waves and AI wave sets keep
`@use_cache(3600, allow_expired_cache=True)`. No new config keys or persisted
state.

Strings: `media.folder.my_waves_hub.name` = "My Waves",
`media.folder.catalog.name` = "Music Catalog",
`media.folder.my_waves.name` = "Personal Waves",
`media.folder.radio.name` = "Radio Stations"; add
`media.folder.chart.name` and `media.folder.new_releases.name`. Existing child
keys stay. Russian and other locales come through the normal translation-key
pipeline; the English source is the fallback until translated.

## Out of Scope

A dedicated "wave from this track" action (#353), a redesign of Discover
recommendations, Chart options or New Playlists rows, and a separate
non-playable "unsupported personal station" card. None of those are needed for
the navigation split described here.
