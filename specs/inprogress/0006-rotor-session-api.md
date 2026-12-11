---
id: "0006"
title: "Expose rotor session tracks and feedback to the Ynison plugin"
size: S
status: inprogress
priority: P1
effort_minutes: 30
feature_id:
---

## Problem Statement

The sibling `yandex_ynison` plugin must continue an existing My Wave rotor
session when it is the active device. The provider currently exposes only
`get_rotor_station_tracks()`, which resolves a station-scoped `_WaveState` and
starts a new session when none exists. The low-level
`rotor_session_tracks()` / `rotor_session_feedback()` client methods are not
reachable without importing provider internals, which the provider isolation
rule forbids.

## Solution Summary

Add two public, additive provider methods:

- `get_rotor_session_tracks(session_id, current_track_id)` — continues exactly
  the supplied session and returns `(tracks, batch_id, ended)`; expired or
  terminated sessions return an empty result with `ended=True` and a log line.
- `send_rotor_session_feedback(session_id, event_type, ...)` — forwards one
  session feedback event; delivery failure returns `False` and is logged by the
  API client.

Neither method touches the provider's private `_WaveState`, creates a new
session, or changes existing browse / My Wave behaviour.

## Acceptance Criteria

1. `get_rotor_session_tracks()` delegates to
   `YandexMusicClient.rotor_session_tracks()` with the supplied ids and returns
   the client tuple unchanged.
2. An expired or terminated session returns `([], None, True)` and logs, without
   raising into the caller.
3. `send_rotor_session_feedback()` forwards event type, track id, batch id and
   played seconds and returns the client's boolean.

## Test Plan

- Unit tests in `tests/test_my_wave.py` for delegation, expired/terminated
  sessions and feedback forwarding/false result.
- Existing My Wave browse and rotor-session tests stay green.
- The downstream Ynison integration is covered by
  `ma-provider-yandex-ynison` spec 0013.
