# Станция Лайт (Micro v1.2)

!!! info ""
    Текст на странице сгенерирован в основном с помощью ИИ, идёт работа над переписыванием
    статей руками.

Розничное имя — **Яндекс Станция Лайт**; в device-tree — `Yandex Station Micro v1.2`
(`yandex,station-micro`). Данные ниже сняты с живого устройства (прошивка quasar 3.21,
`0.369.1.48…20261019`).

Общие для платформы вещи (доступ, прошивка, сеть) — в разделе
[Как это устроено](../internals/architecture.md). Здесь — только то, что специфично для
железа этой модели.

## Платформа в двух словах { #platform }

| Что | Значение |
|---|---|
| SoC | **Amlogic AXG (A113-семейство)**, `amlogic, axg` |
| CPU | 4× ARM Cortex-A53 (part `0xd03` r0p4), до **1.2 ГГц**, governor `interactive` |
| Частоты | 100 / 250 / 500 / 667 / 1000 / 1200 МГц |
| ОЗУ | **~244 МБ** LPDDR (MemTotal 243956 kB) |
| Флеш | **NAND** (не eMMC), UBI поверх MTD |
| Ядро | **Linux 4.9.68 aarch64** (64-бит), PREEMPT, Linaro GCC 6.3 |
| Userspace | **32-бит armhf**, glibc 2.30, `/lib/ld-linux-armhf.so.3`, Buildroot 2020.02.1 |
| TEE | **OP-TEE** (TrustZone), keymaster TA |
| Температура | один `soc_thermal`, idle ~42 °C, пассивное охлаждение |
| Звук | ALSA card0 `AML-AUGESOUND`, усилитель **NTP8910A** (I2C), микрофоны **PDM** |
| Радио | **Unisoc UWE5621** (Wi-Fi 2.4/5 + BT combo, SDIO) |
| Сеть | только Wi-Fi (`wlan0`) + Wi-Fi Direct (`p2p0`); Ethernet — через USB-хаб в [режиме USB Host](../recipes/usb-host.md) |

!!! note "Архитектурная особенность"
    Ядро **64-битное** (aarch64), а весь userspace — **32-битный armhf**. Свой софт
    удобнее собирать статикой под **aarch64/musl** — см.
    [Сборка софта](../internals/toolchain.md).

### Kernel cmdline { #cmdline }

```text
androidboot.serialno=... androidboot.deviceid=... androidboot.localization=RU.RU
androidboot.rpmb_state=0 androidboot.rh_unlock=0
ubi.mtd=system root=ubi0:rootfs rootfstype=ubifs ubi.mtd=bkupgrade
otg_device=1 no_console_suspend printk_no_block ramoops.pstore_en=1 ...
```

Важные флаги: `rh_unlock=0` (закрывает вход по UART, см.
[UART](../start/recovery.md#serial)), `otg_device=1` (Type-C в режиме device — host-режим
включается в рантайме, см. [USB Host](../recipes/usb-host.md)), `ramoops.*` (pstore для крэш-логов).

## Что работает { #features }

| Что | Состояние | Где описано |
|---|---|---|
| Root и SSH | работает | [подмена DNS](../start/root.md) |
| USB Host (OTG) | работает | [USB Host](../recipes/usb-host.md) |
| AirPlay | не проверялось | — |
| Spotify Connect | работает через Spotify Soloist (на одном аккаунте) | [Soloist на Лайт](../recipes/station-lite-spotify-soloist.md) |
| Плеер как Bluetooth-источник | работает | [bt-proxy](../recipes/bt-proxy.md) |
| Свои звуки | работает | [Свои звуки](../recipes/sounds.md) |
| Обработанный микрофон | работает | [VQE и full-duplex](#vqe) |
| Подсветка | работает | [Подсветка Лайт](../recipes/led.md#lite-led) |
| YAM | работает | [YAM и BetterYAM](../recipes/packagemanagers.md#betteryam) |
| Своя LLM | есть нативный GPT; результаты автора адаптации; Quasar Bridge проверен (см. ниже) | [Alisa Voice](../recipes/llm.md#chatgpt-web) |

### Своя LLM через Quasar Bridge { #quasar-bridge }

Гибридный режим [Quasar Bridge](../recipes/llm.md) проверен на этой модели: «Алиса, спроси
нейросеть …» уходит своей модели, обычные команды остаются у Яндекса. Детали, которые
оказались специфичны для `yandexmicro`:

- **Архитектура релиза.** Установщик смотрит `uname -m`; у Лайт 1 ядро `aarch64`, поэтому
  нужен архив **arm64**, а не armv7 (userspace при этом 32-битный — Go-бинарник статический
  и идёт на aarch64-ядре поверх него).
- **Установка целиком по ADB**, без SSH: `adb push` архива → распаковать на колонке
  (`gzip -dc … | tar -xf -`) → `sh install.sh`. Правка эндпоинта и `control.sh apply` —
  как в рецепте.
- **Свой HTTPS-эндпоинт за Let's Encrypt принимается:** в `ca-certificates.crt` колонки
  есть корни `ISRG Root X1` и `ISRG Root X2`, так что мост соединяется с моделью по
  обычному сертификату LE без доработок.

## Получение root { #root }

- Основной способ — [DNS-метод](../start/root.md). Сброс у Лайт свой: сначала подать питание,
  потом сразу зажать кнопку паузы до жёлто-зелёной подсветки.
- На сборках после 21 октября 2026 года (`0.369.1.50…`) —
  [свой сервер обновлений на компьютере](../start/root.md#local-stand)
  с откатом: сброс грузит factory-образ из `recovery` (`0.5.1.20…20230208.factory-4`), сервер
  ставит ему `0.369.1.46.4778262442.20261013.297`, и уже эта сборка включает ADB с root.
- Дальше — [SSH и отключение обновлений](../start/ssh.md).

## Разделы флеша { #partitions }

```text
mtd0  "bootloader"  2 MB     U-Boot / BL2+BL3x
mtd1  "tpl"         2 MB
mtd2  "boot"       10 MB     uImage + dtb
mtd3  "system"     80 MB  -> ubi0:rootfs  (ubifs, RO)
mtd4  "nv"          1 MB  -> /tee (jffs2, RO) — TEE/secure nv
mtd5  "bkupgrade" 105 MB  -> ubi1:bkupgrade (ubifs, RW) = /bkupgrade, сюда же /data
mtd6  "recovery"   50 MB     recovery-образ
```

DT-таблица логических разделов: `boot, cache, crypt, data, instaboot, logo, misc,
recovery, rsv, system, tee` (`instaboot` — snapshot/hibernation, `misc` — recovery-BCB,
`logo` — экран загрузки).

Файловые системы:

- `/` — ubifs **RO** (раздел `system`). dm-verity в ядре есть (`CONFIG_DM_VERITY=y`),
  но на rootfs **не применён** → `mount -o remount,rw /` работает (основа durable-правок,
  см. [Доступ](../start/ssh.md)).
- `/data` → симлинк на `/bkupgrade/data` (ubi1, RW, ~87 МБ, ubifs прозрачно жмёт) —
  сюда ставится свой софт (`/data/opt`).
- `/tmp`, `/run`, `/dev/shm` — tmpfs. `/tee` — jffs2 RO на разделе `nv`.

## Шина I2C и периферия { #i2c }

Две шины Meson I2C: `i2c-0` (`ffd1f000.i2c`, домен EE/cbus) и `i2c-1`
(`ff805000.i2c`, домен AO/aobus).

| Шина:адрес | Чип | Назначение | Статус |
|---|---|---|---|
| `0-0x12` | **AW96103** (aw9610x_sar) | ёмкостный SAR-сенсор (касание/приближение сверху) | ✓ |
| `0-0x37` | CY8CMBR3108 (CapSense) | touch-кнопки (другая ревизия) | ✗ probe −5 |
| `0-0x50` | 24C02 | EEPROM 2 кбит (заводские данные платы) | ✓ |
| `1-0x2a` | **NTP8910A** | Class-D усилитель (активный) | ✓ `TDM-B` |
| `1-0x2c` | TAS5825M | Class-D усилитель (другая ревизия) | ✗ нет pdn_gpio |
| `1-0x54` | SN3112 | LED-драйвер (другая ревизия) | ✗ нет чипа |
| `1-0x5b` | **AW9110** | LED/GPIO-экспандер (кольцо RGB) | ✓ |

!!! info "Про «failed probe» в dmesg"
    На этой ревизии платы живут AW96103, 24C02, NTP8910A и AW9110. Пары
    `cy8cmbr3108` / `tas5825m` / `sn3112` — заготовки под другую ревизию, не распаяны;
    ошибки probe в dmesg — норма.

Инструменты I2C есть прямо на борту (busybox): `i2cdetect`, `i2cget`, `i2cset`,
`i2cdump`, `i2ctransfer`.

!!! danger "Осторожно с записью в I2C"
    Запись в усилитель (`0x2a`) или SAR-сенсор (`0x12`) может сорвать работу Алисы.
    Делать осознанно и с бэкапом регистров (`i2cdump`).

## Индикация { #led }

- `/sys/class/leds/micro:{red,green,blue}:ring{1,2,3}` — **3 RGB-зоны**, яркость
  0–255, пишется из userspace напрямую (sysfs, root).
- Прошивочный плеер анимаций: `/system/vendor/quasar/led_util` (симлинк на `maind`).
- Палитры-калибровки: `ledconfigs/*.json` — матрица 3×3 цветокоррекции
  (`{"type":"matrix","matrix":[[…],[…],[…]]}`).
- Анимации: `ledpatterns/*.led` (33 шт: `alice_listening`, `alice_speaking`, `timer`,
  `volume`, `bluetooth_*`, `call_*`, `error`, `iot_discovery`, `update_applying`, …).

### Формат `.led` (декодирован) { #led-format }

```text
gammacorrection          # заголовок: применять гамма-коррекцию
loop                     # зациклить анимацию
RRGGBB  RRGGBB  RRGGBB   1000   # цвет ring1 ring2 ring3  +  длительность кадра (мс)
1D761D  1D761D  1D761D   1000
2D8624  2D8624  2D8624   1000
...
```

Три hex-цвета (по одному на зону кольца) и время удержания кадра в мс. Формат
тривиально пишется руками → можно делать свои анимации (см.
[Рецепты](../recipes/led.md)).

## Звук { #audio }

- ALSA card0 `AML-AUGESOUND`:
  - `device 0` — `TDM-B` → усилитель NTP8910A (playback **и** capture);
  - `device 1` — `PDM-dummy` capture (микрофонная PDM-матрица).
- `amixer`-контролы: `Master` (0–255), `SPK mute`, `PDM Gain` (0–48), **`Loopback`**
  (аппаратный AEC-reference: TDMIN/PDMIN → TDMOUT), EQ/HCIC, `SPDIFIN Sample Rate`.
- Железо фиксировано на **48000 Гц** (ресемпл делает pipeline).
- Утилиты: `aplay`, `arecord` (запись с микрофонов), `alsamixer`, `alsactl`.
- Громкость: `/system/vendor/quasar/set_volume.sh N` = `amixer set Master N%`.

### VQE и full-duplex { #vqe }

**Проверено на:** `Yandex Station Micro v1.2`, прошивка
`0.369.1.46.4778262442.20261013.297`, октябрь 2026.

В `quasar.cfg` для этой сборки `audiod.audioDevice` задаёт `inRate: 48000`,
`micChannels: 4`, `spkChannels: 2`, `outRate: 16000`, `mainChannel: vqe_0` и VQE
`type: yandex`, `preset: yandexmicro`. `audiosender.spotterChannelName` также равен
`vqe_0`.

`audiosender.availableChannels` содержит восемь каналов:
`raw_mic_0..3`, `raw_spk_0..1`, `vqe_0` и `vqe_bnr`; в `speechkitLogChannels`
перечислены `vqe_0` и `vqe_bnr`. Назначение `vqe_bnr` здесь не интерпретируется —
фиксируется только его наличие в конфигурации.

Обработанный `vqe_0` проверен с внешним realtime-ассистентом: поток нёс речь пользователя
и продолжал поступать во время воспроизведения ответа самой колонкой. Речь поверх ответа
распознавалась и использовалась для перебивания воспроизведения (barge-in). Это подтверждает
практическую пригодность штатного VQE для full-duplex на этой конфигурации; количественное
подавление эха в дБ не измерялось.

SHA-256 проверенных бинарников:

```text
2dad0ffc61ba73d15ea813b754d7a56866d0477c321dcad9138b8d06e14ddbf1  /system/vendor/quasar/maind
df67c7ad9fb9f2f9c473ba2aaed7663a0e898a2c6622993e65d3b8834a0b3646  /system/vendor/quasar/libs/libyandex_evil.so
```

### **Spotify Connect и голосовое управление**

Проверено на Станции Лайт первого поколения (`YNDX-00025`, Micro), прошивка `0.369.1.46.4778262442.20261013.297`, ноябрь 2026.

На колонке запущен официальный клиент **Spotify Soloist ARM64**. Устройство обнаруживается в Spotify Connect, принимает воспроизведение с телефона и выводит звук через встроенный динамик. Проверка проводилась с Spotify Premium.

Несмотря на 32-битный userspace прошивки, 64-битное ядро позволяет запускать ARM64-клиент с отдельным загрузчиком и библиотеками. Для вывода звука используется изолированный **PulseAudio ARM32 → ALSA `dmix_spk_plug`**. Библиотека `libasound.so.2` взята из прошивки: новая Debian ALSA оказалась несовместима с работающим штатным dmix. Системный `/etc/asound.conf` не изменялся.

Голосовое управление реализовано через **Quasar Bridge и дополнительный локальный контроллер**:

- Музыкальные команды передаются в Soloist через локальный WebSocket API.
- Поиск треков, исполнителей, альбомов и плейлистов выполняется через Spotify Web API.
- «Включи мою музыку» запускает коллекцию любимых треков.
- Успешные команды выполняются без дополнительного голосового подтверждения.
- Погода, таймеры и управление домом остаются у штатной Алисы.

В проверенной реализации обращения к Spotify Web API проходят через отдельный шлюз Cloudflare Workers. GPT для обработки музыкальных команд не требуется.

Дополнительно реализованы:

- Управление Spotify физической кнопкой паузы/плей.
- Двусторонняя синхронизация громкости Spotify и колонки.
- Световая индикация паузы, продолжения воспроизведения и изменения громкости.
- Приглушение музыки при обращении к Алисе и на время её ответа с последующим восстановлением громкости.

Службы запускаются автоматически и восстанавливаются supervisor-процессом. Постоянно включённый компьютер не нужен. Из-за небольшого объёма ОЗУ аудиокэш размещён в ограниченном tmpfs с очисткой старых неиспользуемых файлов.

**Ограничения проверки:** это отдельная адаптация, требующая root-доступа и настройки. Автозапуск проверен перезагрузкой.

**Librespot:** на проверенном аккаунте воспроизведение блокировалось ошибкой `audio key 0 1`. Переход на Soloist позволил воспроизводить музыку.

### Потоковое воспроизведение { #stream-playback }

На той же сборке в `quasar.cfg` подтверждены локальные сервисы `mediad` на порту `9900`
и `audioclient` на `9906`. У `audioclient` заданы потоковые профили `OPUS_STREAM`,
`PCM_STREAM` и `PCM_STREAM_WITH_BUFFER`; общий ALSA-выход — устройство `default`.
`OPUS_STREAM` использует GStreamer-цепочку `appsrc ! opusparse ! opusdec ! ... ! alsasink`,
а `PCM_STREAM_WITH_BUFFER` отличается от `PCM_STREAM` включённым буферизующим `multiqueue`.

Это именно конфигурация прошивки, а не API-обещание: формат управляющих IPC-сообщений и
совместимость между версиями quasar нужно проверять отдельно.

## Прочее железо { #hardware }

- **GPIO**: `gpiochip0` (AO, 497–511), `gpiochip1` (EE, 411–496). Именованные:
  `pdn` (power-down усилителя), `sdio_wifi`, `bt_rfkill`, `aw9110_shdn`, `3V3 WLAN`.
- **ADC (SARADC)**: `iio:device0`, 8 каналов (`in_voltageN_raw`) — board-id резисторы,
  определение ревизии.
- **PWM**: `pwmchip0`. **RTC**, **`/dev/hwrng`** (аппаратный ГСЧ), **`/dev/watchdog`**.
- **Вход**: `event0` = `gpio-keys-filter` (физическая кнопка), `event1` = `sar0_pad0`
  (касание через SAR-сенсор).

## Что проверено именно на этой модели { #tested }

- rootfs RW без verity → durable-правки переживают ребут.
- Отключение OTA тремя правками rootfs — работает после перезагрузки.
- Сетевой ADB поднимается по маркерам `/data/quasar/activate_adb_*` + `activate_network_adb`.
- `maind --gst-launch` играет через родной GStreamer.
- Обработанный `vqe_0` проверен с внешним realtime-ассистентом, включая речь поверх
  собственного воспроизведения колонки и barge-in.
- USB Host (OTG) через хаб с питанием: флешки/SSD, Ethernet RTL8153, USB-звук —
  описано в [рецепте USB Host](../recipes/usb-host.md).

Подробности методов — в разделе [«Как это устроено»](../internals/architecture.md).
