 # Станция Миди (factory-9): полностью офлайн root и
последующая настройка

Проверено на **YNDX-00054 / cucumber** с заводской прошивкой:

```text
0.9.1.14.2629069308.20241018.factory-9
```

Результат, подтверждённый на живом устройстве:

- root ADB `uid=0`;
- SSH по ключу на `:2222`, доступ после перезагрузки;
- заблокированные OTA;
- Entware, Luna `0.2.39` и MidiPult `0.9.0`;
- восстановление DNS после перезагрузки и смены Wi-Fi.

 Стенд и Станция могут работать **без выхода в интернет
вообще**. Внешний сервер разблокировки, чужой
DNS и обращения к настоящему облаку не нужны.

!!! danger "Границы результата"
    Не прошивайте чужие образы. Не включайте OTA после root.
    Не открывайте ADB и панель в интернет.
    Factory reset стирает `/data` вместе с SSH-ключами, Entware и
    остальными изменениями.

## Архитектура офлайн-стенда

Нужны:

- OpenWrt с отдельной изолированной сетью для Станции;
- компьютер с Python 3, ADB и локальным `lite-kit`;
 - совместимая с прошивкой цепочка сертификатов из
  публичного исследования;
 - телефон с мобильным интернетом и Bluetooth для передачи
  Wi-Fi-настроек.

Пример схемы без привязки к конкретным адресам:

```mermaid
flowchart LR
    Phone["Телефон"] -->|"BLE"| Station["Станция"]
    Station --> Lab["Изолированная Wi-Fi-сеть"]
    Lab --> Stand["Локальный стенд на компьютере"]
    Stand -.->|"Внешний интернет запрещён"| NoWAN["Нет WAN"]
```

Инварианты:

1. У Станции **нет WAN и нет маршрута в домашнюю LAN**.
 2. Весь DNS гостевой сети идёт только на стенд, включая
   попытки использовать публичные DNS.
 3. HTTP/HTTPS также разрешены только на стенд. IPv6 отключён
   или изолирован отдельно.
 4. Телефон остаётся на мобильном интернете, чтобы
   приложение не попало на подменённый DNS.
 5. На время активации `/check_updates` всегда отвечает
   `{"hasUpdate":false}`.
 6. Никакие ошибки активации не исправляются открытием
   интернета «на минуточку»: сначала смотрим
   фактические запросы.

 Если используются непривилегированные порты
компьютера, на OpenWrt делается DNAT:

| Исходный порт | Порт стенда |
|---|---|
| `53/udp+tcp` | `5353` |
| `80/tcp` | `8080` |
| `443/tcp` | `8443` |

Это позволяет запускать стенд без root на компьютере.

## Почему простой заглушки мало

 Обычный `200 {"status":"ok"}` на всё не работает. Для `factory-9`
нужна вся цепочка.

### DNS

Локально отвечать нужно минимум для:

```text
quasar.yandex.net
quasar.yandex.ru
scbh.yandex.net
oauth.yandex.ru
uniproxy.alice.yandex.net
```

 Учитывайте DNS search suffix: запросы могут приходить как
`quasar.yandex.net.lan` или `.lab`. IP
 стенда должен быть фиксированным и принадлежать сети,
из которой Станция может его достичь.

### `/generate_204`

 Возвращает `204` и `X-Start-Time` — время в микросекундах. Это
не только проверка связи, но и
источник времени для Станции.

### `/uni.ws` — обязательно WebSocket

Нельзя отвечать обычным JSON. Нужен RFC 6455 handshake:

```text
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: <SHA1(key + GUID), Base64>
```

 Дальше канал остаётся открытым; на WebSocket ping отвечаем
pong. Иначе Станция сообщает «нет
интернета» и не доходит до регистрации.

### `/token`

Нужен OAuth-JSON с непрозрачным токеном `y0__…`, а не JWT `eyJ…`:

```json
{
  "access_token": "y0__localCockpit",
  "expires_in": 31536000,
  "token_type": "bearer",
  "uid": 1000000001,
  "login": "offline",
  "refresh_token": "local:refresh:0",
  "scope": "quasar"
}
```

 Перед ответом обязательно полностью прочитать тело
POST, иначе оставшиеся байты будут разобраны как
следующий HTTP-метод и дадут `501`.

### `/register`

```json
{"status":"ok","remoteActivation":true,"hasCriticalUpdate":false}
```

### `/check_updates`

```json
{"hasUpdate":false}
```

### `/get_sync_info`

 В конфиге должны присутствовать не только `adbd`, но и
верхнеуровневые признаки завершения
настройки:

```json
{
  "status": "ok",
  "remoteActivation": true,
  "server_time": 1797960000,
  "time": 1797960000,
  "config": {
    "system_config": {
      "remoteActivation": true,
      "adbd": {
        "remoteActivation": true,
        "network": true,
        "fullDurationMs": 31536000000
      }
    },
    "device_config": {},
    "adbd": {"remoteActivation": true, "network": true}
  },
  "adbd": {"remoteActivation": true, "network": true},
  "sync_info": {
    "adbd": {"remoteActivation": true},
    "network": {"connected": true}
  }
}
```

 Допускаются и другие поля настоящего ответа. Во время
офлайн-стенда `unbound.forwarders` оставляется
пустым; внешний DNS Станции всё равно приходит по DHCP.

## Порядок активации

1. Поднять стенд и проверить каждый endpoint отдельно.
 2. Включить изоляцию и запрет OTA **до первого включения
   Станции**.
 3. Сделать сброс Миди задней кнопкой отключения
   микрофона при подаче питания.
4. Передать Wi-Fi-настройки через «Дом с Алисой».
5. Наблюдать последовательность:

```text
/generate_204 → /uni.ws → /token → /register → /check_updates → /get_sync_info
```

6. Проверить ADB:

```sh
adb connect <STATION_IP>:5555
adb -s <STATION_IP>:5555 shell id
adb -s <STATION_IP>:5555 shell cat /system/vendor/quasar/version_full
```

Ожидается `uid=0(root)` и точная `factory-9`.

 Сообщение «нет интернета» само по себе не является
диагнозом: смотрим, на каком endpoint цепочка
остановилась.

## Закрепление ADB и OTA

Маркеры именно этой сборки:

```text
/data/quasar_activate_adb_quasmodrom
/data/quasar_activate_network_adb
```

Закрепление:

```sh
chattr +i /data/quasar_activate_adb_quasmodrom /data/quasar_activate_network_adb
```

До любых системных правок забрать оригиналы:

```sh
adb pull /system/vendor/quasar/activate_adb.sh
adb pull /system/vendor/quasar/launch.json
adb pull /system/vendor/quasar/device_ota_update.sh
adb pull /system/vendor/quasar/ota_script.pub
adb pull /system/vendor/quasar/version_full
```

Затем использовать `contrib/yandex-noupdate.sh`:

```sh
sh /data/opt/yandex-noupdate.sh
sh /data/opt/yandex-noupdate.sh status
```

 На этой сборке скрипт успешно подменяет ключ,
заглушает установщик и убирает `updatesd`. После
перезагрузки `maind --updatesd` не должен запускаться.

## SSH по ключу

 Ядро имеет `CONFIG_COMPAT=y`, поэтому проверенный статический
ARM32 Dropbear запускается, хотя
userspace самой `factory-9` — AArch64/glibc 2.30.

 Практический результат: Dropbear `2026.94`, порт `2222`, вход
**только по ключу**. Автозапуск
`/etc/init.d/S99zdropbear`.

После установки обязательно проверить:

```sh
ssh -i <private_key> -p 2222 root@<STATION_IP> id
/etc/init.d/S99zdropbear restart
```

Не оставлять пустой пароль или ADB в недоверенной сети.

## Особенность unbound на factory-9 { #unbound-factory-9 }

 В этой сборке **нет системного пользователя `unbound`**.
Запуск падает:

```text
fatal error: user 'unbound' does not exist.
```

 Если офлайн-шаблон также удалил штатные `serverParams`,
правка только текущего
 `/etc/unbound/unbound.conf` недолговечна: после перезагрузки файл
перегенерируется.

 На проверенном устройстве решено запуском resolver от `root`
в двух местах, чтобы правка сохранялась
и при загрузке, и при смене Wi-Fi:

- `/etc/init.d/S70unbound` — перед `start-stop-daemon`;
 - `/lib/dhcpcd/dhcpcd-hooks/21-unbound.conf` — после формирования `$ucf`,
  перед `change_file`.

Идемпотентная строка:

```sh
sed -i '/^[[:space:]]*username:/d; /server:/a\        username: "root"' /etc/unbound/unbound.conf
```

 Для `$ucf` в DHCP-хуке используется путь к временному
файлу, а не постоянный конфиг напрямую.

 Перед переносом на другую сборку сначала проверьте
наличие пользователя и штатные параметры. Это
 локальная особенность проверенной `factory-9`, а не
универсальная рекомендация для всех Станций.

## Entware, Luna и MidiPult

Проверенная последовательность:

1. `yse bootstrap` (нужен рабочий DNS и HTTP до `bin.entware.net`).
2. Статический musl `curl` в `/opt/bin/curl`, затем `opkg update`.
3. Пакеты `python3`, `lighttpd`, `lighttpd-mod-cgi`, `lighttpd-mod-proxy`, `ffmpeg`.
4. `websocket-client==1.9.2` через pip; при отсутствии pip — `get-pip.py`.
5. Luna `0.2.39` (`yandexmidi`, musl), слушает только `127.0.0.1:8099`.
6. MidiPult `0.9.0` на `:8055`.

SHA-256 проверенной Luna:

```text
2815464179ed105f1e969d4683e5a1699dd6c5ee1954d4655987e120f8dcabfb
```

Проверка после установки:

```sh
/opt/bin/curl -s http://127.0.0.1:8055/cgi-bin/status.py
/opt/bin/curl -s 'http://127.0.0.1:8055/cgi-bin/speak.py?check=1'
```

 Ожидаются `luna:true`, `tts:true`, `websocket:true`. Поле `glagol:false`
означает только то, что
 облачный аккаунт не восстановлен; локальная панель и
TTS при этом работают.

## Что ещё проверено после перезагрузки

- назначенный SSID и IP поднимаются автоматически;
- ADB и SSH по ключу доступны;
- `updatesd` не запущен;
- DNS отвечает;
- Luna и MidiPult поднимаются автоматически;
- `/` остаётся `ro`.

 AirPlay, Spotify Connect, USB Host, произвольный ASR с микрофонов,
локальный Zigbee-координатор и
 полное восстановление штатного облачного аккаунта в
этой работе не проверялись.

## Благодарности

- `krevetkqqq/lite-kit` — базовый стенд;
- `Roboct424/ya-station-cockpit` — разбор офлайн OAuth и WebSocket;
 - `bishoptype/yandex-station-midi-deepseek` — независимая проверка этой
  же `factory-9`;
- участники Yandex Station Extended — исследования Миди, SSH и OTA.
