# Рецепты

Что можно сделать с колонкой после [получения доступа](../start/index.md#root-by-model).

| Рецепт | Что даёт | Модели |
|---|---|---|
| [USB Host (OTG)](usb-host.md) | флешки и SSD, USB-Ethernet, USB-наушники/ЦАП через хаб | Лайт, Станция 2 |
| [AirPlay](airplay.md) | колонка как приёмник AirPlay 2 | Мини 3, Лайт 1, Станция 1; Лайт 2 — вместе с Алисой |
| [Station-airplay с Luna](airplay-luna.md) | AirPlay 2, голосовые команды, настройка подсветки | Мини 2, Лайт 2, Станция 2; остальные — по профилю |
| [Плееры как Bluetooth](bt-proxy.md) | любой MPRIS-плеер — Bluetooth-источник Алисы: фокус, «дальше / пауза», общая громкость | Лайт 2 / Plum |
| [Свои звуки](sounds.md) | проигрывание файлов и потоков, звук при включении | все Amlogic |
| [Обработанный микрофон](microphone.md) | штатный VQE-выход 16 кГц на Linux-ПК | Лайт 2 / Plum; Мини 2 — по отчёту автора адаптации |
| [Fastfetch](fastfetch.md) | информер с логотипом Алисы | все `aarch64` |
| [Подсветка](led.md) | управление кольцом, возврат штатных анимаций, формат `.led`, панель GPT | Лайт, Лайт 2, Мини 2, Мини 3, Станция 2 |
| [YAM и BetterYAM](packagemanagers.md) | плагины `.yap` с веб-панелью и Lua API к подсветке, кнопкам, датчикам, голосовым командам | `aarch64`; BetterYAM — Мини |
| [Голосовой спутник Home Assistant](home-assistant.md) | Assist через Pulsar, свой выбор распознавания и голоса | Лайт 2 / Plum |
| [Спутник Home Assistant на Станции Макс](max-home-assistant.md) | Assist и плеер Music Assistant через pulsar-max, «Алиса» распознаётся на колонке | Макс с Zigbee (`YNDX-00052`) |
| [SoundCloud голосом](station1-soundcloud.md) | воспроизведение треков и плейлистов через AliceBridge без HDMI | Станция 1 |
| [ТВ-набор и веб-пульт](station1-tv.md) | быстрый веб-пульт с паролем и управление HDMI-выходом | Станция 1 |
| [Ограничение метрик](station1-privacy.md) | отключение AppMetrica без удаления Quasar с гарантированным откатом | Станция 1 |
| [Бэкенд (Self-hosted)](bekend-self-hosted.md) | собственный сервер вместо облака Яндекса (quasard, v3rt3p) | Станция 2, Мини 1/2 |
| [Своя LLM вместо Алисы](llm.md) | гибрид с LLM и Home Assistant ([Quasar Bridge](llm.md#quasar-bridge)), свой бэкенд ([quasard](quasard.md)) или [ChatGPT Voice: нативно или через ПК](llm.md#chatgpt-web) | Quasar Bridge — Станция 2, Миди, Лайт по данным проекта; quasard — ~1.56 и 3.x; ChatGPT — Лайт 1/2, Мини 2/3 и Станция 2, мост — Лайт 2 и Мини 2 |
| [Tailscale на колонке](tailscale.md) | своя LLM по закрытой сети Tailscale, мимо порезанного Cloudflare | Мини 2 |
| [Своё слово вызова (Мини 2)](wake-word-mini2.md) | второе слово вызова рядом с «Алиса»: своя TFLite-модель вместо заводской | Мини 2 |
| [Колонка без Яндекса](standalone.md) | заблокированные подписочные Станции | — |
| [Отключение обновлений](station1-disable-updates.md) | остановка цикла обязательного OTA, из-за которого Алиса отвечает с ошибками | проверено на Станции 1, прошивка 2.369.5.46 |
| [Откат на `.117` и отключение автообновления](mini3-117-rollback.md) | запись в корневой раздел после отката | Мини 3 с root по ADB на `.127` или `.128` |
| [Ограничить отправку метрик](station1-privacy.md) | обратимая блокировка узлов аналитики | проверены применение и откат на Станции 1 |
| [Spotify Connect](spotify.md) | колонка как приёмник Spotify (Soloist или librespot) и «Алиса, поставь …» через Spotify | Станция 2 |
| [Spotify через Soloist](station-lite-spotify-soloist.md) | официальный Spotify Connect, Алиса поверх музыки, голосом через Quasar Bridge | Станция Лайт (`yandexmicro`) |
| [Spotify голосом на Станции 1](station1-spotify.md) | Spotify TV и голосовой мост, Free или Premium; установка из AliceBridge или с Windows | проверено на Станции 1, Android 6.0.1 |
| [SoundCloud голосом на Станции 1](station1-soundcloud.md) | первый трек голосом, пауза и перемотка; установка из AliceBridge | проверено на Станции 1, Android 6.0.1 |
| [Яндекс Музыка без цензуры с Full Music](full-music.md) | полные студийные записи, громкость по комнатам и подсветка в цвет обложки | Мини 2, Лайт 2, Станция 2 |
| [Яндекс Музыка без цензуры (F_ckCensor-Station)](fkc-station-proxy.md) | автономный Rust IPC-прокси (~1.2 МБ, ~2.3 МБ ОЗУ) без YAM/Luna и патчинга `maind` | проверено на Мини 2 |
| [YouTube Music](youtube-music.md) | ytm-alice: YouTube Music голосом, из веб-панели и трансляцией с телефона | Лайт 1, Мини 2 |
| [Debian на Станции 1](station1-debian.md) | Debian 13 со своим ядром Linux 7.3 рядом с Алисой или вместо неё, одной командой; удаление возвращает сток | проверено на Станции 1, прошивка 2.369.5.46 |
| [ТВ-набор для Станции 1](station1-tv.md) | веб-пульт в браузере телефона, ТВ-лаунчер, YouTube (SmartTube) и VPN (v2rayNG) на HDMI | проверено на Станции 1, Android 6.0.1 |
| [MidiPult — веб-панель](midipult.md) | дисплей, кольцо, плеер, радио, нейросеть, VPN и сценарии в браузере | проверено на Станции Миди, прошивка 0.369.1.46.4778262955.20261013 |
| [YaJarvis](yajarvis.md) | голосовой ИИ-ассистент на колонке, Яндекс Музыка и YouTube, умный дом с Zigbee, VPN и веб-панель | проверено на Лайт 1 и Миди |

Готовые скрипты собраны в каталоге
[`contrib/`](https://github.com/Marker284/yandex-station-extended/tree/main/contrib), их
назначение описано в [его README](https://github.com/Marker284/yandex-station-extended/blob/main/contrib/README.md).
