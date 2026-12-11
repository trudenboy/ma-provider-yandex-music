=== "English"

    # Browse Structure

    The provider maps the Yandex Music API into Music Assistant's Browse tree.
    The root has two hubs for the provider's own content and the standard
    library folders:

    - **My Waves** — the dynamic My Wave, the account's personal wave
      suggestions, wave modes and saved presets.
    - **Music Catalog** — Chart, New Releases, Picks, Mixes, Featured Waves,
      AI Wave Sets and the full rotor station catalog.

    ---

    ## Full tree

    ```
    Yandex Music
    ├── My Waves
    │   ├── My Wave                     ← rotor/station/user:onyourwave/tracks
    │   │   ├── [tracks…]
    │   │   └── Load more
    │   ├── Personal Waves              ← rotor/stations/dashboard
    │   │   └── [station → rotor/station/<id>/tracks]
    │   ├── Wave Modes                  ← user:onyourwave + mode settings
    │   │   └── [mode → rotor/station/user:onyourwave#<mode>/tracks]
    │   └── My Presets [if configured]  ← saved mode settings
    │       └── [preset → rotor/station/user:onyourwave#preset_<n>/tracks]
    │
    ├── Music Catalog
    │   ├── Chart                       ← chart
    │   ├── New Releases                ← new-releases + albums
    │   ├── Picks                       ← landing("mixes") + tags(<slug>)
    │   │   ├── Mood                     (chill, sad, romantic, party…)
    │   │   ├── Activity                 (workout, focus, morning…)
    │   │   ├── Era                      (80s, 90s, 2000s, retro…)
    │   │   └── Genres                   (rock, jazz, classical…)
    │   │       └── [tag → tags(<slug>).playlists]
    │   ├── Mixes                       ← tags(<season>).playlists
    │   ├── Featured Waves              ← landing-blocks/waves
    │   │   └── [category → station → rotor/station/<id>/tracks]
    │   ├── AI Wave Sets                ← landing-blocks/mixes-waves
    │   │   └── [category → station → rotor/station/<id>/tracks]
    │   └── Radio Stations              ← rotor/stations/list
    │       ├── genre
    │       ├── mood
    │       ├── activity
    │       ├── epoch
    │       └── [other API-returned categories]
    │
    ├── Collection                       ← liked tracks/artists/albums, user playlists
    ├── Pinned                           ← Yandex pins
    └── Listening History                ← recently played items
    ```

    ---

    ## My Waves

    ### My Wave

    **API:** `rotor/station/user:onyourwave/tracks`

    - Tracks are fetched from the Yandex Rotor API.
    - A **Load more** button at the bottom fetches the next batch.
    - Rotor feedback (start / finish / skip) is sent automatically.
    - This is the dynamic playlist My Wave; it also appears in the library
      playlists list.

    See [My Wave](my-wave.md) for details.

    ### Personal Waves

    **API:** `rotor/stations/dashboard`

    - The account's current personalized wave suggestions.
    - Each card keeps the title, image and station ID returned by the
      dashboard; the generic rotor station name is not substituted.
    - Opening a card starts exactly that station.

    ### Wave Modes and My Presets

    - **Wave Modes** applies built-in diversity/mood/language settings to
      `user:onyourwave` (Discover, Calm, Active, Russian, Without Words…).
    - **My Presets** appears only when at least one preset is saved in the
      provider settings; selecting one applies its stored settings.

    ---

    ## Music Catalog

    ### Chart

    **API:** `chart`

    - Up to 20 tracks from Yandex's current chart.
    - Playable as a folder, so the whole chart can be queued.

    ### New Releases

    **API:** `new-releases`, then `albums` for the returned IDs

    - Up to 20 new album releases.
    - Non-playable as a folder to avoid queueing whole albums accidentally.

    ### Picks

    **API:** Tag discovery — `landing("mixes")`; tag validation and playlists — `tags(<slug>)`

    - Tags are discovered dynamically; only tags that return playlists are
      shown.
    - Grouped into Mood, Activity, Era and Genres.
    - Empty categories are hidden. Discovery is cached for 1 hour; tag
      playlist contents for 10 minutes.

    ### Mixes

    **API:** `tags(<season>)` — seasonal tags (`winter`, `summer`, `autumn`…)

    - Only seasons with active playlists are shown.

    ### Featured Waves

    **API:** `landing-blocks/waves`

    - Yandex-curated wave categories and their stations.

    ### AI Wave Sets

    **API:** `landing-blocks/mixes-waves`

    - Parameterized AI wave sets grouped by category; each station plays as
      radio through Rotor.

    ### Radio Stations

    **API:** `rotor/stations/list`; tracks — `rotor/station/<category>:<tag>/tracks`

    - The full rotor catalog, grouped by `category:tag` (genre, mood, activity,
      epoch…).
    - Station folders have artwork and start a radio stream directly.

    ---

    ## Library folders

    ### Collection

    Mirrors the synced Music Assistant library: Tracks, Artists, Albums,
    Playlists, Podcasts and Audiobooks, depending on the enabled features.

    ### Pinned

    Your Yandex pins: artists, albums and playlists.

    ### Listening History

    Recently played tracks and albums from Yandex.

    ---

    ## Legacy paths

    The old root folders are no longer listed, but their browse paths keep
    working indefinitely, so saved bookmarks and queue entries do not break:

    | Legacy path | Content now under |
    | --- | --- |
    | `for_you` | Picks/Mixes overview |
    | `picks`, `mixes` | Music Catalog → Picks/Mixes |
    | `radio`, `waves` | Music Catalog → Radio Stations |
    | `radio/my_waves`, `waves/my_waves` | My Waves → Personal Waves |
    | `waves_landing`, `radio/waves_landing` | Music Catalog → Featured Waves |
    | `my_wave_modes` | My Waves → Wave Modes |
    | `my_wave_presets` | My Waves → My Presets |
    | `my_waves_set` | Music Catalog → AI Wave Sets |

    Legacy paths keep returning legacy child paths; opening a bookmark does
    not redirect into the new tree.

    ---

    ## Locale-aware naming

    Folder names are resolved from the provider's `strings.json` through
    translation keys, so they follow the Music Assistant language. English is
    the source and fallback; for example:

    | English | Russian |
    | --- | --- |
    | My Waves | Мои волны |
    | Music Catalog | Каталог музыки |
    | Personal Waves | Персональные волны |
    | Radio Stations | Радиостанции |

    ---

    ## Caching summary

    | Data | Cache TTL |
    |------|-----------|
    | Tag discovery (Picks) | 1 hour |
    | Tag playlist contents | 10 minutes |
    | Dashboard (Personal Waves) | 10 minutes |
    | Chart / New Releases | 1 hour |
    | Featured Waves / AI Wave Sets | 1 hour |
    | Wave station list | fetched on demand |
    | My Wave tracks batch | not cached (live) |

=== "Русский"

    # Структура Browse

    Провайдер отображает данные Yandex Music API в дерево Browse в Music Assistant.
    В корне — два хаба собственного контента провайдера и стандартные разделы библиотеки:

    - **Мои волны** — динамическая «Моя волна», персональные предложения
      аккаунта, режимы волны и сохранённые пресеты.
    - **Каталог музыки** — Chart, New Releases, Подборки, Миксы, Featured Waves,
      AI Wave Sets и полный каталог радиостанций Rotor.

    ---

    ## Полное дерево

    ```
    Yandex Music
    ├── Мои волны (My Waves)
    │   ├── My Wave (Моя волна)        ← rotor/station/user:onyourwave/tracks
    │   │   ├── [треки…]
    │   │   └── Load more
    │   ├── Personal Waves             ← rotor/stations/dashboard
    │   │   └── [станция → rotor/station/<id>/tracks]
    │   ├── Wave Modes                 ← user:onyourwave + настройки режима
    │   │   └── [режим → rotor/station/user:onyourwave#<mode>/tracks]
    │   └── My Presets [если настроены] ← сохранённые настройки
    │       └── [пресет → rotor/station/user:onyourwave#preset_<n>/tracks]
    │
    ├── Каталог музыки (Music Catalog)
    │   ├── Chart                      ← chart
    │   ├── New Releases               ← new-releases + albums
    │   ├── Picks (Подборки)           ← landing("mixes") + tags(<slug>)
    │   │   ├── Mood (Настроение)
    │   │   ├── Activity (Активность)
    │   │   ├── Era (Эпоха)
    │   │   └── Genres (Жанры)
    │   │       └── [тег → tags(<slug>).playlists]
    │   ├── Mixes (Миксы)              ← tags(<season>).playlists
    │   ├── Featured Waves             ← landing-blocks/waves
    │   │   └── [категория → станция → rotor/station/<id>/tracks]
    │   ├── AI Wave Sets               ← landing-blocks/mixes-waves
    │   │   └── [категория → станция → rotor/station/<id>/tracks]
    │   └── Radio Stations             ← rotor/stations/list
    │       ├── genre (Жанры)
    │       ├── mood (Настроение)
    │       ├── activity (Активность)
    │       ├── epoch (Эпоха)
    │       └── [другие категории API]
    │
    ├── Collection (Коллекция)          ← понравившиеся треки/исполнители/альбомы, плейлисты
    ├── Pinned (Закреплённое)           ← закреплённые элементы Яндекса
    └── Listening History (История)     ← недавно прослушанное
    ```

    ---

    ## Мои волны

    ### My Wave (Моя волна)

    **API:** `rotor/station/user:onyourwave/tracks`

    - Треки получаются через Rotor API Яндекса.
    - Кнопка **Load more** загружает следующую пачку.
    - Обратная связь (старт / завершение / пропуск) отправляется автоматически.
    - Это динамический плейлист; он также доступен в списке плейлистов библиотеки.

    Подробнее — [My Wave](my-wave.md).

    ### Personal Waves (Персональные волны)

    **API:** `rotor/stations/dashboard`

    - Актуальные персональные предложения волн аккаунта.
    - Карточка сохраняет название, обложку и ID станции из dashboard; общее
      жанровое имя станции не подставляется.
    - Открытие карточки запускает именно эту станцию.

    ### Wave Modes и My Presets

    - **Wave Modes** применяет встроенные настройки разнообразия/настроения/языка
      к `user:onyourwave` (Discover, Calm, Active, Russian, Without Words…).
    - **My Presets** появляется только при наличии сохранённых пресетов;
      выбор пресета применяет его настройки.

    ---

    ## Каталог музыки

    ### Chart

    **API:** `chart`

    - До 20 треков текущего чарта Яндекса.
    - Папка playable: весь чарт можно поставить в очередь.

    ### New Releases

    **API:** `new-releases`, затем `albums` для полученных ID

    - До 20 новых альбомов.
    - Папка non-playable, чтобы случайно не поставить в очередь все альбомы.

    ### Picks (Подборки)

    **API:** обнаружение тегов — `landing("mixes")`; валидация и плейлисты — `tags(<slug>)`

    - Теги обнаруживаются динамически; показываются только теги с плейлистами.
    - Группируются в Настроение, Активность, Эпоху и Жанры.
    - Пустые категории скрываются. Обнаружение кэшируется на 1 час, содержимое
      плейлистов — на 10 минут.

    ### Mixes (Миксы)

    **API:** `tags(<season>)` — сезонные теги (`winter`, `summer`, `autumn`…)

    - Показываются только сезоны с активными плейлистами.

    ### Featured Waves

    **API:** `landing-blocks/waves`

    - Кураторские категории волн Яндекса и их станции.

    ### AI Wave Sets

    **API:** `landing-blocks/mixes-waves`

    - Параметрические AI-волны, сгруппированные по категориям; каждая станция
      играет как радио через Rotor.

    ### Radio Stations (Радиостанции)

    **API:** `rotor/stations/list`; треки — `rotor/station/<category>:<tag>/tracks`

    - Полный каталог Rotor, сгруппированный по `category:tag` (жанр, настроение,
      активность, эпоха…).
    - Папки станций имеют обложки и сразу запускают радио.

    ---

    ## Разделы библиотеки

    ### Collection (Коллекция)

    Отражает синхронизированную библиотеку Music Assistant: треки, исполнители,
    альбомы, плейлисты, подкасты и аудиокниги — в зависимости от включённых функций.

    ### Pinned (Закреплённое)

    Закреплённые в Яндексе исполнители, альбомы и плейлисты.

    ### Listening History (История)

    Недавно прослушанные треки и альбомы Яндекса.

    ---

    ## Legacy-пути

    Старые корневые папки больше не показываются, но их browse-пути продолжают
    работать, чтобы закладки и элементы очереди не ломались:

    | Старый путь | Где теперь |
    | --- | --- |
    | `for_you` | Обзор Picks/Mixes |
    | `picks`, `mixes` | Каталог → Picks/Mixes |
    | `radio`, `waves` | Каталог → Radio Stations |
    | `radio/my_waves`, `waves/my_waves` | Мои волны → Personal Waves |
    | `waves_landing`, `radio/waves_landing` | Каталог → Featured Waves |
    | `my_wave_modes` | Мои волны → Wave Modes |
    | `my_wave_presets` | Мои волны → My Presets |
    | `my_waves_set` | Каталог → AI Wave Sets |

    Legacy-пути продолжают возвращать старые дочерние пути; закладка не
    перенаправляется в новое дерево.

    ---

    ## Локализация названий

    Названия папок разрешаются из `strings.json` через translation keys и следуют
    языку Music Assistant. Английский — источник и fallback; например:

    | English | Русский |
    | --- | --- |
    | My Waves | Мои волны |
    | Music Catalog | Каталог музыки |
    | Personal Waves | Персональные волны |
    | Radio Stations | Радиостанции |

    ---

    ## Сводная таблица кэширования

    | Данные | TTL кэша |
    |--------|----------|
    | Обнаружение тегов (Picks) | 1 час |
    | Содержимое плейлистов тегов | 10 минут |
    | Dashboard (Personal Waves) | 10 минут |
    | Chart / New Releases | 1 час |
    | Featured Waves / AI Wave Sets | 1 час |
    | Список радиостанций | запрашивается по требованию |
    | Пачка треков Моей волны | не кэшируется (живой стрим) |
