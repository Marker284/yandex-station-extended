# Алиса с ПК через UniProxy (JSON, TTS и Алиса Про `b"AAPI"`)

Колонки и хабы на платформе Quasar общаются с облаком Яндекса через единый
WebSocket-шлюз `wss://uniproxy.alice.yandex.net/uni.ws` (и QUIC
`uniproxy-quic.alice.yandex.net:8443/uni.ws`). Имея root-доступ к устройству,
можно вытащить `OAuth`-токен из памяти `maind` и полноценно ходить в Алису с ПК:
как в старую болталку (JSON), так и в **Алису Про / YandexGPT** (бинарный
Protobuf `b"AAPI"`), а также синтезировать произвольную речь (`TTS.Generate`).

!!! warning "Не публикуйте свои токены"
    `oauth_token` (`y0_...`) даёт полный доступ к вашему аккаунту Алисы и умному
    дому. Никогда не выкладывайте его в публичные репозитории и скриншоты.

## Какие протоколы работают поверх `uni.ws` { #protocols }

| Режим | Транспорт / формат | Что даёт |
|---|---|---|
| Классический (2017) | JSON (`System.SynchronizeState` + `Vins.TextInput`) | Поиск, внешние навыки, пуши в приложение, старая болталка `GeneralConversation` |
| Алиса Про (YandexGPT) | Бинарный Protobuf (`b"AAPI"` + `TClientMessage`) | Генеративные ответы YandexGPT (`effective_alice_2_settings.mode = "Pro"`) + озвучка |
| Прямой TTS | JSON (`TTS.Generate`) | Озвучка произвольного текста выбранным голосом (`shitova.gpu`, `ermil`, `jane`, `oksana`, `zahar`) |

Во всех трёх режимах озвучка приходит в бинарных WebSocket-фреймах в формате
**Ogg Opus (48 кГц, mono)** с 4-байтовым big-endian заголовком `streamId` в начале
каждого фрейма (достаточно отбросить первые 4 байта `payload[4:]`, чтобы получить
валидный `.ogg`). Поток завершается JSON-сообщением `{"streamcontrol": {"action": 0, ...}}`.

## Что реально проверяет сервер { #auth }

По итогам проверок с разными заголовками и подменой полей:

- **Жёстко проверяются только два токена:** `oauth_token` аккаунта (`y0_...`) и
  `auth_token` (`aliced.apiKey` из `/system/vendor/quasar/quasar.cfg`, на прошивках
  Quasar это `51ae06cc-5c8f-48dc-93ae-7214517679e6`). При невалидном `oauth_token`
  сервер отвечает `System.InvalidAuth`.
- **`device_id`, `device_model`, `platform`, `os_version` не валидируются** по базе
  устройств — сервер принимает даже произвольные ASCII-строки.
- **`app_id` переключает персону Алисы Про:** при `app_id: "aliced"` сервер считает
  клиент устройством Quasar (голосовой формат без эмодзи, подставляет название
  модели по `device_model` — например, `"Saturn"` определяется как «Яндекс Хаб»).
  Любой другой `app_id` переводит Алису Про в режим обычного веб-чата со смайликами.
- Для работы стриминга `DeferredAliceResponse` в режиме Про нужен флаг
  `"supports_streaming_response"` в `supported_features`.
- Для корректного определения даты и времени в `application` нужно передавать
  `client_time` (`YYYYMMDDTHHMMSS`) и `timestamp` (Unix time), иначе сервер считает
  дату как `1 января 1970 года`.

## Как вытащить токены с устройства { #extract }

На устройстве файл `/data/quasar/account_storage.dat` зашифрован, но расшифрованный
`OAuth`-токен лежит в оперативной памяти процесса `maind --platformd`:

1. **Конфиг и ключ приложения:** `/system/vendor/quasar/quasar.cfg` (`aliced.apiKey`,
   `app_id`, `app_version`, `supportedFeatures`, `experiments`).
2. **`device_id`:** `/data/quasar/gsdkTokens.json` (поле `id`).
3. **`oauth_token`:** поиск по регулярному выражению `y0_[A-Za-z0-9_-]{30,120}`
   в читаемых/записываемых регионах `/proc/<pid>/mem` процесса `maind --platformd`.

## Устройство бинарного протокола `b"AAPI"` { #aapi }

В современных прошивках (`useProtoAliceApi: true`) `maind` отправляет бинарные
WebSocket-кадры вида:

```text
[4 байта: b"AAPI" (0x49504141)] + [сериализованный NAlice.NAliceApi.TClientMessage]
```

Основные теги (извлечены из `maind` без `.proto`-дескрипторов):

- `TClientMessage`: `field 1` → `TEvent`.
- `TClientMessage.TEvent`:
  - `field 1` → `TEventHeader` (`MessageId = 1`, `varint = 4`, `SubRequestId = 8`)
  - `field 2` → `TextInput` (`NAlice.TAliceRequestProto`)
  - `field 5` → `TSynchronizeStateRequest` (`OAuthToken = 1`, `ApiKey = 2`, `TClientInfoProto = 3`)
- `TAliceRequestProto` (`TextInput`):
  - `field 2` → `TClientInfoProto`
  - `field 3` → `TRequest`: `field 1` = `TEvent` (`Type = 2` для `text_input`, `Text = 5`),
    `field 3` = `Experiments`, `field 5` = `AdditionalOptions` (`OAuthToken = 1`,
    `SupportedFeatures = 4`), `field 6` = `VoiceSession`, `field 14` = `"directive"`
  - `field 11` → `THeader` (`RequestId = 4`, `DeviceId = 5`)

Ответы в режиме Про приходят в JSON-директивах `DeferredAliceResponse` в поле
`serialized_response` (Base64-закодированный Protobuf), откуда извлекается чистый
текст без TTS-разметки, а следом идут бинарные чанки `Ogg Opus`.

## Готовый консольный клиент { #client }

Готовая реализация на чистом Python (только стандартная библиотека, с
автопереподключением, интерактивным чатом, `--pro`, `--tts` и скриптами
автовыгрузки конфига с устройства `fetch_config.bat` / `fetch_config.sh`):

- Репозиторий: [github.com/koteey/alice_cli](https://github.com/koteey/alice_cli)