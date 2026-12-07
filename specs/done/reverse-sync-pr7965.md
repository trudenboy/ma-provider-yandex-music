# Reverse-sync: upstream PR #7965

Ported from music-assistant/server#7965 into `yandex_music` (also supersedes #7930).

## Summary

Adds `"provides": ["artist", "album", "track", "playlist", "audiobook", "podcast"]` to `provider/manifest.json` so Music Assistant can advertise supported media types directly from the provider manifest. Resolved the snapshot-merge conflict on `codeowners` casing (`@TrudenBoy`).
