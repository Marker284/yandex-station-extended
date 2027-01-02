# Умный хаб Яндекса

!!! info ""
    Текст на странице сгенерирован в основном с помощью ИИ, идёт работа над переписыванием
    статей руками.

Розничное имя — **Умный хаб Яндекса** (Yandex Smart Home Hub); кодовое имя —
**Saturn** (device-tree `Yandex Saturn`, `yandex,saturn` / `amlogic, axg`). Это **не
колонка**: устройство без динамика и микрофонов, выделенный **хаб умного дома** —
мост **Zigbee + Bluetooth + ИК** к экосистеме Яндекса. Платформа при этом та же
Amlogic AXG + Buildroot + quasar, поэтому приёмы доступа/прошивки общие.

!!! info "Хаб использует ту же программную платформу, что и Станции"
    Хаб построен на той же quasar-платформе, что и Станции (тот же `maind`, те же
    механизмы доступа и OTA), и интересен сообществу теми же методами. Главное
    отличие по железу — **нет аудиотракта**, зато есть ИК-приёмопередатчик и Zigbee.

## Платформа в двух словах { #platform }

| Что | Значение |
|---|---|
| SoC | **Amlogic AXG** (`amlogic, axg`) |
| CPU | 4× Cortex-A53 (`0xd03`), до **1.2 ГГц** |
| ОЗУ | **~244 МБ** (MemTotal 243920 kB) |
| Флеш | NAND, UBI поверх MTD (разметка как у минислушателей) |
| Ядро | Linux **4.9.68** aarch64 (сборка 20260924) |
| Userspace | Buildroot **2020.02.1** |
| Аудио | **нет** (ни звуковых карт, ни PCM, ни микрофонов) |
| Умный дом | **Zigbee** (`zigbee_control`) + **Bluetooth** (`sdio_bt`) |
| ИК | **приём и передача** (`meson-ir` + `meson-ir-tx`) — универсальный пульт/бластер |
| Индикация | один RGB-светодиод статуса (`saturn:{red,green,blue}:main`, `leds_pwm`) |
| Звуковой сигнал | **pwm-beeper** (пищалка) |
| RTC | **PCF8563** (`0-0x51`) |
| Радио | **Unisoc** (`vlsicomm` + `aml_sdio` + `sdio_bt`) |
| quasar | 3.21 (`0.369.1.0.4698823002.20260924`), роль только `--platformd` |

## Что работает { #features }

| Что | Состояние | Где описано |
|---|---|---|
| Root и SSH | работает на сборке 24.09.2026 | [подмена DNS](../start/root.md) |
| Алиса (UniProxy / TTS) | работает с ПК при передаче device_model: "Saturn" в UniProxy с OAuth-токеном от maind | [алиса через хаб](#differences) |
| USB Host (OTG) | не проверялось | — |
| Подсветка | не проверялось | — |
| YAM | не проверялось | — |

## Получение root { #root }

Основной способ — **[подмена DNS](../start/root.md)**, как на остальных моделях на Amlogic.
Проверен на сборке от 24 сентября 2026 года. После него — [SSH и отключение
обновлений](../start/ssh.md).

## Чем отличается { #differences }

- **Нет аудио вообще** — `## sound cards` пуст (`--- no soundcards ---`), PCM нет,
  микрофонов нет. Это чистый хаб, не колонка.
- **ИК-приёмопередатчик** `meson-ir` (RX) + `meson-ir-tx` (TX) — может **принимать и
  отправлять** инфракрасные команды (управление телевизорами/кондиционерами как
  ИК-бластер).
- **Zigbee** (`zigbee_control`) + **Bluetooth** — радиомосты умного дома.
- **pwm-beeper** — звуковой сигнал (вместо динамика).
- Минимальная индикация — **один RGB-светодиод** статуса (PWM, `leds_pwm`), без
  кольца/дисплея.
- quasar запускает только **`--platformd`** (нет `--mediad` — воспроизводить нечего).
- **Сервер Яндекса принимает хаб как полноценную Алису** — несмотря на отсутствие
  аудиотракта, при подключении к UniProxy (`wss://uniproxy.alice.yandex.net/uni.ws`)
  с `OAuth`-токеном из памяти `maind` и `device_model: "Saturn"` (как в JSON, так и в
  бинарном Protobuf `b"AAPI"` для Алисы Про) облако распознаёт устройство как
  «Центр умного дома „Яндекс Хаб“» и отдаёт как текстовые ответы, так и синтез речи (TTS).

## Алиса через UniProxy

Сервер Яндекса (`wss://uniproxy.alice.yandex.net/uni.ws`) принимает `device_model: "Saturn"` как устройство с Алисой при `app_id: "aliced"` и отдаёт как текстовые ответы (включая режим Алиса Про), так и TTS-озвучку.

Как повторить:

1. На устройстве по SSH достать `oauth_token` из памяти процесса `maind --platformd` (`account_storage.dat` зашифрован, но в RAM токен лежит открыто):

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

2. Взять `aliced.apiKey` из `/system/vendor/quasar/quasar.cfg` и `id` из `/data/quasar/gsdkTokens.json`.
3. Передать эти данные в клиент, который ходит на `wss://uniproxy.alice.yandex.net/uni.ws` с `device_model: "Saturn"` и `app_id: "aliced"` (например, [alice_cli](https://github.com/koteey/alice_cli): заполнить `alice_config.json` или прогнать `fetch_config.bat` / `fetch_config.sh`, затем запустить `python alice_cli.py --pro --play`).

## Разделы флеша { #partitions }

```text
mtd0 "bootloader" 2 MB
mtd1 "tpl" 2 MB
mtd2 "boot" 10 MB
mtd3 "system" 80 MB -> ubi0:rootfs (ubifs, RO)
mtd4 "nv" 1 MB
mtd5 "bkupgrade" ~105 MB -> ubi1 (RW) = /bkupgrade
mtd6 "recovery" 50 MB
```

Разметка идентична минислушателям на AXG (256 МБ NAND, UBI). rootfs — ubifs **RO**.

## Шина I2C и периферия { #i2c }

| Шина:адрес | Чип | Назначение |
|---|---|---|
| `0-0x50` | 24C02 | EEPROM (заводские данные) |
| `0-0x51` | **PCF8563** | RTC |

(Остальная периферия — Zigbee/ИК/beeper/LED — не на I2C, а через SoC-блоки и GPIO.)

## Вход { #input }

- `meson-ir` — приём ИК (обучение с пультов).
- `meson-ir-tx` — передача ИК (эмуляция пультов).
- `pwm-beeper` — звуковой сигнал.
- `gpio-keys` — кнопка(и).

## Что ещё проверить { #todo }

- **ИК-бластер из своих скриптов:** доступ к `meson-ir-tx` (`/dev/lirc*` или sysfs) —
  слать произвольные ИК-коды (управление ТВ/кондиционером помимо Яндекса).
- **Обучение ИК:** снимать коды с пультов через `meson-ir`.
- **Zigbee-координатор:** что за радиочип за `zigbee_control`, можно ли использовать
  как обычный Zigbee-coordinator (Z2M/ZHA).
- Отключение OTA и durable-доступ — по общей схеме [Платформы](../start/root.md).

*Данные для этой страницы собрал **@guccimemer** — спасибо за вклад.*
