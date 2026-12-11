---
id: "0005"
title: "Separate personal waves from the shared music catalog in browse"
size: L
status: todo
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
Pinned bookmarks to the existing browse paths must keep working.

## Solution Summary

Add two explicit hubs to the provider root: **My Waves** (the My Wave playlist,
the account's personal wave suggestions, wave modes, saved presets and AI wave
sets) and **Music Catalog** (picks by mood/activity/era/genre, seasonal mixes,
featured waves and the full rotor station catalog). Keep every existing browse
URI routable as an alias so stored bookmarks and queue paths do not break; the
old `for_you`, `radio`, `waves`, `waves_landing`, `my_wave_modes`,
`my_wave_presets` and `my_waves_set` folders stay available by path even when
they are no longer listed at the root. Personal cards keep the title, image and
station ID returned by the dashboard; the generic station name is used only
when the dashboard title is empty. A personal station that cannot be started is
shown as a non-playable card with an explicit unsupported label instead of
being silently replaced by the ordinary My Wave.

## Acceptance Criteria

1. The provider root lists one **My Waves** hub and one **Music Catalog** hub;
   the My Wave playlist, Collection, Pinned and Listening History remain
   directly reachable.
2. My Waves contains the existing My Wave playlist, the dashboard's personal
   stations, wave modes, saved presets (only when configured) and the AI wave
   sets; opening each child returns the same items as the corresponding legacy
   path.
3. Music Catalog contains picks (mood/activity/era/genres), mixes, featured
   waves and the full rotor station catalog; categories with no API data are
   not shown, as today.
4. Every legacy path that worked before (`for_you`, `picks`, `mixes`, `radio`,
   `waves`, `radio/waves/my_waves`, `radio/waves/waves_landing`,
   `my_wave_modes`, `my_wave_presets`, `my_waves_set`) still resolves to the
   same content; no stored bookmark or queue path raises or returns an empty
   list solely because of the reorganization.
5. Personal station cards use the title, image and station ID from the
   dashboard response; a non-empty dashboard title is never replaced by the
   generic rotor station name. Two personal stations that resolve to the same
   rotor tag remain distinguishable by their dashboard names and item IDs.
6. Starting a personal card opens that card's exact station; when the station
   is unsupported, the card is non-playable and labelled explicitly, and
   ordinary My Wave is never started in its place.
7. Personal suggestions refresh when the dashboard cache expires (10 minutes
   today); featured waves and AI wave sets keep their 1-hour cache. No new
   persisted state is introduced.
8. Tests cover the new hub routes, the legacy alias routes, preserved personal
   names and the unsupported-station behaviour; the full suite, Ruff, mypy and
   pre-commit pass.

## Test Plan

- `tests/test_browse_waves_hub.py`: root shows both hubs; hub children match
  the legacy handlers; legacy aliases resolve to the same items; a missing
  dashboard response hides the personal section; an unsupported station is
  non-playable and keeps its dashboard name.
- `tests/test_my_wave.py` / `tests/test_radio_browse_lifecycle.py`: existing
  My Wave, wave-mode and preset expectations stay unchanged.
- `tests/test_browse_router.py`: route precedence for the new hubs and the
  legacy aliases, including trailing `/next` pagination.
- Manual verification in MA: navigate both hubs, start a personal card, then
  open an old bookmark to `radio/waves/my_waves` and to `for_you`.

## Sequence Diagram

```mermaid
sequenceDiagram
    participant MA as Music Assistant
    participant R as BrowseRouter
    participant P as YandexMusicProvider
    participant API as Yandex API

    MA->>R: browse(provider://my_waves_hub/personal)
    R->>P: _browse_personal_waves(path)
    P->>API: rotor/stations/dashboard (cache 10 min)
    API-->>P: station_id, title, image
    P-->>MA: playable cards with dashboard titles
    MA->>R: browse(provider://my_waves_hub/personal/genre:rock)
    R->>P: _browse_wave_station("genre:rock", path)
    P->>API: rotor/session (station_id)
    API-->>P: tracks + session ids
    P-->>MA: tracks + "Load more"
    MA->>R: browse(provider://radio/waves/my_waves)
    R->>P: legacy alias handler
    P-->>MA: same personal cards
```

## Data Model

New browse folder identifiers (route-only, nothing persisted):

- `MY_WAVES_HUB_FOLDER_ID = "my_waves_hub"`
  - `my_wave` (existing playlist, unchanged)
  - `personal` → dashboard stations, currently reached via
    `radio/waves/my_waves`
  - `modes` → existing `my_wave_modes` handler
  - `presets` → existing `my_wave_presets` handler
  - `ai_sets` → existing `my_waves_set` handler
- `CATALOG_FOLDER_ID = "catalog"`
  - `picks` → existing `picks` handler
  - `mixes` → existing `mixes` handler
  - `featured_waves` → existing `waves_landing` handler
  - `waves` → existing `radio`/`waves` handler

Alias table (old URI → handler, all retained):

| Legacy URI | Handler |
| --- | --- |
| `for_you` | picks/mixes overview |
| `picks` | picks |
| `mixes` | mixes |
| `radio`, `waves` | rotor station catalog |
| `radio/waves/my_waves` | personal stations |
| `radio/waves/waves_landing` | featured waves |
| `my_wave_modes` | wave modes |
| `my_wave_presets` | saved presets |
| `my_waves_set` | AI wave sets |

Personal station item: `item_id` = dashboard `station_id` (e.g.
`genre:rock`), `name` = dashboard title (fallback: rotor station name only
when the dashboard title is empty), `image` = dashboard image, `is_playable`
= true only when the station can be started. Unsupported stations keep the
dashboard title, set `is_playable = false` and carry a localized
`wave_unsupported` label.

Caches: dashboard stations keep `@use_cache(600, allow_expired_cache=True)`;
featured waves and AI wave sets keep `@use_cache(3600,
allow_expired_cache=True)`. No config keys, database rows or persisted
browse state are added or changed.

## Out of Scope

A dedicated "wave from this track" action on the track page (#353) needs a
provider/MA frontend surface and is tracked separately; this spec only makes
the existing navigation explicit and preserves the current station behavior.
