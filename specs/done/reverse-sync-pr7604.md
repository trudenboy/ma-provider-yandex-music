# Reverse-sync: upstream PR #7604

Ported from music-assistant/server#7604 into `yandex_music`.

## Summary

Marks the `artists`, `albums`, and `playlists` subfolders under Collection as `is_playable=False` so users cannot accidentally queue an entire library folder at once, leaving only the `tracks` folder directly playable. Includes a regression test in `tests/test_browse_collection.py`.
