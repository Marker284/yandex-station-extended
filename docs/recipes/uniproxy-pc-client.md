# Алиса на ПК через UniProxy

Устройства на Quasar общаются с сервером Яндекса через `wss://uniproxy.alice.yandex.net/uni.ws`. Если есть root-доступ к устройству, можно достать токен из памяти `maind` и запускать Алису прямо с ПК: в старом режиме болталки, в режиме Алисы Про и для озвучки произвольного текста.

## Как работают режимы

- Классический режим: никак не отличается от того, что в данный момент на заводских колонках Яндекса.
- Алиса Про: ответы от YandexGPT и озвучка от него же.
- Прямой TTS: озвучка любого текста голосом из следущего списка:
 `shitova.gpu` (или просто `shitova`), `oksana`, `jane`, `omazh`, `alyss`, `zahar`, `ermil`, `anton_samokhvalov`.

Аудио приходит в бинарных WebSocket-фреймах в формате Ogg Opus, первые 4 байта каждого фрейма занимает streamId. Чтобы получить готовый файл в формате ogg, достаточно отбросить первые 4 байта каждого фрейма. Конец потока отмечен JSON-сообщением `{"streamcontrol": {"action": 0}}`.

## Авторизация и параметры

- Сервер проверяет только oauth_token аккаунта и auth_token из `/system/vendor/quasar/quasar.cfg`.
- Поля device_id, device_model, platform и os_version по базе устройств не проверяются, подходят любые ASCII-строки.
- При значении `app_id: "aliced"` Алиса отвечает как умная колонка без эмодзи, а модель устройства подставляется по device_model. При любом другом app_id Алиса Про отвечает как чат со смайликами.
- Для работы Алисы Про в supported_features должен быть флаг supports_streaming_response.
- В application нужно передавать client_time и timestamp, иначе дата на сервере сбрасывается на 1 января 1970 года, а время - 3:00.

## Получение токенов с устройства

Файл `/data/quasar/account_storage.dat` зашифрован, но расшифрованный токен находится в оперативной памяти процесса `maind --platformd`
Для того чтобы вытащить сей файл, выполните следущий скрипт:

```sh
python3 -c '
import os, re
pid = next(p for p in os.listdir("/proc") if p.isdigit() and "--platformd" in open(f"/proc/{p}/cmdline", "rb").read().decode("utf-8", "ignore"))
mem = open(f"/proc/{pid}/mem", "rb")
for l in open(f"/proc/{pid}/maps"):
    s = l.split()
    if len(s) < 2 or "r" not in s[1] or "w" not in s[1]: continue
    a, b = [int(x, 16) for x in s[0].split("-")]
    if b - a > 50*1024*1024: continue
    try:
        mem.seek(a)
        for m in re.findall(b"y0_[A-Za-z0-9_-]{30,120}", mem.read(b - a)):
            print(m.decode())
    except Exception: pass
'
```

Дополнительно потребуются aliced.apiKey из `/system/vendor/quasar/quasar.cfg` и id из `/data/quasar/gsdkTokens.json`.

## Клиент

=== "Информация"
    Консольный клиент на Python без сторонних библиотек со всеми тремя режимами и скриптами автовыгрузки конфига по SSH: [alice_cli](https://github.com/koteey/alice_cli).

=== "Как выглядит"

    ![izobrazhenie 2026 12 14 224517916](../assets/images/uniproxy-pc-client-izobrazhenie-2026-12-14-224517916-ordh.png)