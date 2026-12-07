# Reverse-sync: upstream PR #8105

Ported from music-assistant/server#8105 into `yandex_music`.

## Summary

Upstream enabled Ruff's `BLE001` (blind-except) rule for the remaining providers. Narrowed two broad `except Exception` catches to specific exceptions (`aiohttp.ClientError`, `TimeoutError`, `ValueError`) in wave cover fetching and stream probing, and added explanatory `# noqa: BLE001` comments on the remaining intentional broad catches where upstream/library error types vary. No user-visible behaviour change.
