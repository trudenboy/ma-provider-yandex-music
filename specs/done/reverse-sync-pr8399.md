# Reverse-sync: upstream PR #8399

Ported from music-assistant/server#8399 into `yandex_music`.

## Summary

Updates the track parser syrupy snapshots (`tests/__snapshots__/test_parsers.ambr`) to include the new `disc_subtitle: None` field introduced in upstream `music-assistant-models`. Test-snapshot-only change; no runtime behaviour change.
