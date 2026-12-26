# AirPlay (Shairport Sync)

!!! info "Совместимо с устройствами Яндекс"
    Станция 2: Проверенно пользователем [Ananas](https://github.com/Ananas-channel)

    Станция Миди: [iamnovye](https://github.com/iamnovye)



Станция как приёмник **AirPlay 2** для iPhone, iPad и Mac. Выберите способ для своей модели.

| Колонка | Что делаем |
|---|---|
| Любая Linux-станция (Лайт, Лайт 2, Мини 1–3, Миди, Станция 2, Стрит, Станция 3) | [лёгкий приёмник Station AirPlay, ничего не меняет в станции](#station-airplay) |
| Станция Миди (cucumber), ручная сборка | [набор на Entware с граблями под 4-канальный динамик](#station-midi) |
| Мини 3 с уже установленным пакетом `/data/shairport` | [чиним две известные проблемы скриптом](#fix) |
| Лайт 2 (Plum) | [своя сборка, AirPlay виден Алисе как Bluetooth-телефон](#lite2) |
| Станция 2 | [готовый набор из исходников](#station-2-bundle) |
| Лайт 1 (Micro) | [самостоятельный приёмник AirPlay 2, без интеграции с Алисой](#lite1) |
| Станция 1 с Android 6 и AliceBridge | [установка AirPlay 2 одним скриптом](#station-1) |

## Station AirPlay: лёгкий приёмник для всех Linux-станций { #station-airplay }

[Station AirPlay](https://github.com/skrashevich/station-airplay) — отдельный
приёмник AirPlay 2, написанный с нуля специально для Яндекс Станций. Это не
очередная сборка Shairport Sync, а собственная реализация, поэтому она устроена
проще и аккуратнее, чем варианты выше.

**Чем он лучше:**

- **Ничего не меняет в станции.** Не правит конфиги прошивки и Алисы, не
  останавливает её плеер, не трогает громкость и настройки звука, не отключает
  обновления. Звук идёт тем же штатным путём, что и у самой станции.
- **Поэтому уживается с чем угодно.** Station AirPlay можно поставить рядом с
  любыми другими программами на станции — он не мешает им, а они ему. Нельзя
  только держать одновременно второй AirPlay-приёмник: они займут одни и те же
  порты.
- **Лёгкий.** Это один файл размером около 4 МБ. Не нужны Entware, avahi, dbus,
  nqptp и прочие дополнительные службы — всё необходимое уже внутри.
- **Одна инструкция на все модели.** Не нужно искать свой рецепт под каждую
  станцию: подходящий пакет выбирается по модели автоматически.

**Пауза голосом.** С версии 0.2.0 музыку с телефона можно ставить на паузу и продолжать
через Алису: «Алиса, пауза», «Алиса, поставь музыку на паузу», «Алиса, продолжай». «Стоп»,
«хватит» и «выключи музыку» тоже ставят на паузу — телефон остаётся подключённым, и потом
можно сказать «продолжай». Команды работают, пока к станции подключён телефон, и включены
сразу, настраивать ничего не нужно. Обычные просьбы к Алисе — погода, таймеры и остальное —
работают как раньше. Переключать треки и менять громкость пока можно только с телефона.
Если нужно больше команд (громкость, включение и выключение AirPlay голосом), посмотрите
[Quasar Bridge](llm.md#bridge-airplay): в нём свой встроенный приёмник AirPlay, поэтому
ставьте что-то одно — его или Station AirPlay.

**Подходит для:** Лайт, Лайт 2, Мини 1, Мини 2, Мини 3, Мини 3 Про, Миди,
Станция 2, Стрит, Станция 3. Нужен root-доступ.
**Не подходит для:** Станции Макс и Станции 1-го поколения — они работают на
Android.

Воспроизведение с iPhone проверено на Миди и Станции 2, в том числе на обеих
сразу (групповое воспроизведение). С версии 0.2.2 станция не замолкает, когда в
AirPlay-группу добавляют HomePod mini, и не теряет синхронизацию при изменении
состава группы — проверено на Станции 2 вместе с HomePod mini. На остальных
моделях пакет ставится, но звук с iPhone пока подтверждён не везде — если
проверите на своей, [сообщите](../contributing.md).

### Установка { #station-airplay-install }

1. Получите root на станции — [инструкция для вашей модели](../start/index.md#root-by-model).
2. Поставьте новую версию YAM (менеджер пакетов на самой станции) —
   [как это сделать](packagemanagers.md#install). Старый YAM 0.1.x с пакетами
   `.yap` не подойдёт.
3. Если на станции уже стоит другой AirPlay (любой из рецептов выше), сначала
   отключите или удалите его.
4. Подключитесь к станции (ADB или SSH) и выполните **на станции**:

    ```sh
    yam registry add official https://repo.yse.wtf/v2 \
      --key ed25519:5Rz8F47uftWVU5kLgWYhprkEZ4rpP2kecUge/a7KQas=
    yam install skrashevich/station-airplay
    ```

    Первую команду можно пропустить, если официальный реестр YAM у вас уже
    добавлен.

5. Проверьте, что всё в порядке:

    ```sh
    station-airplay -check
    station-airplay-service status
    ```

Приёмник запускается сразу после установки и сам стартует после перезагрузки.
На iPhone откройте «Пункт управления» → AirPlay и выберите станцию.

!!! tip "Без YAM"
    На [странице релизов](https://github.com/skrashevich/station-airplay/releases)
    есть и обычные архивы для ARM64 и ARMv7 со своим установщиком
    `scripts/install.sh`. Порядок установки описан в
    [README проекта](https://github.com/skrashevich/station-airplay#автономный-архив).

### Управление и удаление { #station-airplay-control }

```sh
station-airplay-service stop      # остановить
station-airplay-service start     # запустить
station-airplay-service disable   # остановить и не запускать после перезагрузки
station-airplay-service enable    # снова включить
```

Удалить: `station-airplay-service disable`, затем
`yam remove skrashevich/station-airplay`.

Если станции нет в списке AirPlay, проверьте, что телефон и станция подключены
к одной Wi-Fi-сети и роутер не изолирует клиентов. Если станция пропадает через
несколько минут, смотрите раздел про [IGMP snooping](../internals/gotchas.md#igmp).
Журнал работы: `/data/yam/var/skrashevich.station-airplay/receiver.log`.

## Станция Миди: AirPlay 2 на Entware вручную { #station-midi }

Не путайте Миди со Станцией 2. У Миди кодовое имя `cucumber` (в системе `Yandex Cucumber DVT2`), а `yandexmidi` называется Станция 2, для неё есть [отдельный набор](#station-2-bundle).

Проверено на Миди: Amlogic A5, aarch64, ядро 5.4.180, звуковая карта AML-AUGESOUND. Пакеты из Entware: shairport-sync-openssl 4.3.6-5, nqptp 1.2.4-1, avahi-dbus-daemon 0.9_rc5-1, dbus 1.16.2-4, libsoxr 0.1.3-3. iPhone видит колонку и играет на неё, после перезагрузки всё поднимается само. По tcpdump PTP идёт unicast на портах 319 и 320.

Если нужно поставить и забыть, берите [Station AirPlay](#station-airplay): он проще и ничего в станции не меняет. Этот раздел для тех, кто собирает всё руками, здесь собраны проблемы, которые встретились именно на Миди.

### Схема { #station-midi-scheme }

Пакеты ставятся из Entware:

```text
opkg install shairport-sync-openssl nqptp avahi-dbus-daemon dbus alsa-utils
```

Запускать по порядку: dbus, avahi, nqptp, shairport-sync. Avahi нужен для mDNS. Всё это стартует скрипт `airplay.sh`, а его вызывает `/etc/init.d/S98airplay`. Прошивка при загрузке запускает `S*` из `/etc/init.d`, папку `/opt/etc/init.d` она не трогает.

### Конфиги { #station-midi-config }

`/opt/etc/shairport-sync.conf`:

```text
general = {
    name = "Bedroom Speaker";
    interpolation = "soxr";
    airplay_device_id = 0xAABBCCDDEEFFL;   // MAC wlan0 без двоеточий, с 0x и L
    // mixer_control_name НЕ задаём: программная громкость, см. «Грабли»
};
alsa = {
    output_device = "airplay4";   // стерео на 4 канала, см. asound.conf ниже
    output_backend = "alsa";
};
```

`/opt/etc/asound.conf`. Динамик у Миди четырёхканальный, и обычное стерео попадает только на низкочастотные излучатели, отсюда глухой звук. Маршрут ниже отправляет левый канал на оба левых излучателя, правый на оба правых:

```text
pcm.airplay4 {
    type plug
    slave.pcm "route4ch"
}
pcm.route4ch {
    type route
    slave { pcm "hw:0,0"; channels 4 }
    ttable.0.0 1    # L → НЧ левый
    ttable.1.1 1    # R → НЧ правый
    ttable.0.2 1    # L → ВЧ левый
    ttable.1.3 1    # R → ВЧ правый
}
```

В `/opt/etc/avahi/avahi-daemon.conf` задайте `host-name=bedroom-speaker` и `use-ipv6=no`. Зачем отключать IPv6, написано ниже.

### Грабли { #station-midi-gotchas }

- Звук глухой, слышно только бас. Карта `hw:0,0` работает как TDM-A на четыре канала: два низкочастотных и два высокочастотных излучателя, усилители Fs2105. Shairport по умолчанию выдаёт два канала, и высокочастотные молчат. Помогает маршрут `route` из конфига выше. Карта принимает S16, S24 и S32_LE на частотах от 32000 до 96000 Гц, так что обычные 44100 проходят.

- В логе `deviceid=00:00:00:00:00:00` и `No NQPTP master clock`, звук рвётся. Без своего идентификатора AirPlay 2 не может поднять PTP-часы. Пропишите `airplay_device_id`: это MAC wlan0 без двоеточий, с 0x в начале и L в конце. MAC можно узнать командой `cat /sys/class/net/wlan0/address`. Параметр `interface = "wlan0"` идентификатор сам не подставляет.

- На минимальной громкости колонка орёт. Микшер Master на Миди почти не ослабляет сигнал, громкость на деле задают чипы Fs2105. С `mixer_control_name = "Master"` ползунок на iPhone крутит регулятор, от которого ничего не меняется. Если этот параметр не задавать, shairport регулирует громкость программно, и ползунок работает.

- PTP уходит в IPv6, часы не синхронизируются. iPhone по умолчанию ведёт PTP и аудиосессию по IPv6 link-local, в логе при этом `Can't find timingPeerInfo addresses` и `No NQPTP master clock`. Нужно оставить только IPv4: в avahi `use-ipv6=no` и вдобавок `sysctl -w net.ipv6.conf.wlan0.disable_ipv6=1`. После этого PTP идёт unicast на 319/320 и часы синхронизируются. Алиса и Джарвис без IPv6 на wlan0 работают как раньше, их серверы отвечают по IPv4.

- Старый файл nqptp в shm. Если перед запуском nqptp не удалить `/dev/shm/nqptp`, часы мастера после прошлой сессии не поднимутся. Удаляйте его каждый раз: `rm -f /dev/shm/nqptp`.

- Dbus из Entware не стартует, потому что уже работает системный. Скрипт `S20dbus` проверяет `pidof dbus-daemon`, находит dbus прошивки (тот, что в `/run/dbus/`) и решает, что запускать ничего не надо. Сокет `/opt/var/run/dbus/system_bus_socket` при этом не появляется, и avahi падает с `Failed to contact D-Bus daemon`. Проверяйте сокет, а не процесс:

    ```text
    [ -S /opt/var/run/dbus/system_bus_socket ] || /opt/bin/dbus-daemon --system --fork
    ```

- Avahi пишет `Failed to find group 'nogroup'`. В образе Миди такой группы нет, добавьте в `/etc/group` строку `nogroup:x:65534:`. Ещё avahi нужен machine-id: `dbus-uuidgen --ensure=/opt/etc/machine-id`.

- Выход ALSA у карты один. У `pcm0p` одно устройство воспроизведения, поэтому пока подключён AirPlay, плеер и голос Джарвиса молчат. Если сессия AirPlay подвисла, колонка молчит, пока не убить shairport-sync. Поэтому стартер завершает сессию и перезапускает приёмник, чтобы освободить карту.

Иконку HomePod на iPhone получить не вышло. Если выдать приёмник за HomePod (`model=AudioAccessory` в TXT-записи mDNS), iOS ждёт сопряжения через HomeKit, а shairport его не умеет: иконка меняется, но звук пропадает. Пробовали патчить все вхождения и только TXT-запись, сломались оба варианта. Иконка остаётся обычной, как у AirPlay-колонки.

## Станция 1: AirPlay 2 через AliceBridge { #station-1 }

**Проверено на Станции 1 (tulip, Android 6.0.1 / SDK 23):**
`shairport-sync-openssl 4.3.6-3` (AirPlay 2), `nqptp 1.2.4-1`,
`avahi-dbus-daemon 0.8-10`, `dbus 1.16.2-3` из Entware.
Владелец подтвердил приём и воспроизведение с iPhone 26 октября 2026.
После последующей перезагрузки проверены запуск четырёх служб и ответ
`RTSP/1.0 200 OK`. Новый установщик выполнен на этой настроенной Станции;
повторная установка сохранила конфигурацию и не создала копий демонов.
Установка всех отсутствующих пакетов на чистой Entware и другие модели
пока не проверены.

Нужны root и Entware, установленные через
[AliceBridge](../start/root-android.md#station-1), доступ к интернету и iPhone,
iPad или Mac в той же локальной сети. HDMI и ТВ-набор не требуются.
Метрики и SoundCloud устанавливаются отдельно и для AirPlay не нужны.

### Установка на Станцию 1 { #station-1-install }

В терминале **Станции** в AliceBridge выполните:

```sh
/system/bin/curl -fL --cacert /system/vendor/quasar/ca-certificates.crt \
  https://raw.githubusercontent.com/Marker284/yandex-station-extended/main/contrib/station1-airplay.sh \
  -o /data/local/tmp/install-airplay.sh &&
sh /data/local/tmp/install-airplay.sh
```

Один файл устанавливает отсутствующие пакеты, подготавливает dbus и Avahi,
настраивает динамик `plughw:1,0` и добавляет запуск через
`/data/dropbear/start.sh`. Изменяемые файлы сначала сохраняются в
`/data/station1-airplay/backups/`. Существующая конфигурация рабочей сборки
AirPlay 2 сохраняется. Скрипт не запускает музыку, не меняет громкость,
не останавливает Алису и не блокирует метрики.

На iPhone откройте «Пункт управления» → AirPlay → «Яндекс Станция».
Громкость сначала уменьшите на телефоне.

### Настройки Станции 1 { #station-1-config }

В `/opt/etc/shairport-sync.conf` используются:

```text
general = {
    name = "Яндекс Станция";
    output_backend = "alsa";
    mdns_backend = "avahi";
    audio_backend_buffer_desired_length_in_seconds = 0.5;
};
alsa = {
    output_device = "plughw:1,0";
    use_precision_timing = "no";
};
```

`plughw` пересчитывает 44,1 кГц AirPlay в 48 кГц динамика. Отключённый точный
тайминг и буфер 0,5 секунды устранили прерывания на проверенной Станции.
Лёгкая Entware-сборка `shairport-sync-mini` с mbedTLS на ней не прошла
проверку `Apple-Challenge` у iPhone; используется сборка OpenSSL.

Автозапуск идёт в порядке dbus → Avahi → nqptp → shairport-sync.
Для проверки процессов используется `/sbin/busybox pidof`, поскольку
системный `pidof` этой прошивки возвращает неверный результат.
У Avahi отключается ограничение `rlimit-nproc`, мешающее запуску рядом
с процессами Android. Системный `/etc/passwd` и учётная запись root не меняются.

### Проверка и отключение { #station-1-control }

```sh
sh /data/station1-airplay/install.sh status
sh /data/station1-airplay/install.sh disable
sh /data/station1-airplay/install.sh enable
```

`disable` останавливает AirPlay и nqptp и запрещает их следующий запуск.
Общие dbus и Avahi остаются запущенными. `enable` снимает запрет.
Пакеты и резервные копии сохраняются.

Если колонка не видна, проверьте одну Wi-Fi-сеть, изоляцию клиентов и multicast.
Если подключение есть, а звука нет, остановите другую музыку: прямой ALSA-выход
может быть занят Алисой. Этот вариант не добавляет смешивание нескольких плееров
и управление AirPlay голосом Алисы.

## Починка готового пакета { #fix }

**Проверено на Станции Мини 3:** `shairport-sync 4.3.7` (AirPlay 2) + `nqptp 1.2.4`.
На других моделях пути те же, а патч `airplayd` применяется, только если байты
в нужном месте совпадают.

Скрипт [`contrib/yandex-station-airplay-fix.sh`](https://github.com/Marker284/yandex-station-extended/blob/main/contrib/yandex-station-airplay-fix.sh)
чинит две проблемы уже установленного пакета AirPlay. Нужны:

- доступ root по ADB — [шаг 1](../start/root.md);
- сам пакет в `/data/shairport`: `airplay.sh`, `airplayd`, `ap2/shairport-sync-ap2`.
  Откуда его взять, в вики пока не описано — [подскажите](../contributing.md), если знаете.

!!! tip "Приёмник пропадает с телефона через несколько минут"
    Частая причина — IGMP snooping на роутере без querier: колонка перестаёт получать mDNS.
    Признаки и решение — в [подводных камнях](../internals/gotchas.md#igmp).

### Установка фикса


С компьютера:

```sh
./contrib/yandex-station-airplay-fix.sh 192.168.1.50:5555
```

| Флаг | Что делает |
|---|---|
| `--status` | только показать состояние |
| `--with-autostart` | автозапуск через `/etc/init.d/S99zairplay` |
| `--no-patch` | не патчить `airplayd`, поставить только хуки |
| `--uninstall` | убрать хуки, вернуть оригинальный `airplayd` |
| `--force` | патчить даже при несовпадении байтов (опасно) |

После переустановки пакета AirPlay (`airplay.sh setup`) запустите скрипт ещё раз —
конфиг пересоздаётся без хуков.

### Использование

На iPhone/Mac в той же Wi-Fi-сети: «Пункт управления» → AirPlay → выберите колонку.

Пока играет AirPlay, **Алиса выключена**. После паузы или остановки она возвращается
примерно через 2 секунды. Play надёжнее нажимать с телефона: после возврата Алисы
кнопку на колонке могут поймать оба демона.

### Что чинит скрипт

1. **AirPlay подключается, но звука нет** (или он появляется только после смены трека).
   `airplayd` зависает при вызове `time()` или `localtime_r()` и перестаёт читать
   `/tmp/sps.fifo`, а `shairport-sync` блокируется на записи. Скрипт патчит 4 байта по
   смещению 7344 и убирает этот вызов. Побочный эффект: может перестать обновляться время
   на дисплее (если важно — `--no-patch`).
2. **Пауза запускает Яндекс.Музыку.** `/dev/input/event1` читают и `airplayd`, и
   `maind --platformd`. Скрипт ставит хуки `shairport-sync`: на старте воспроизведения
   quasar (Алиса) останавливается, на паузе/остановке — запускается снова.

## Станция Лайт 2: AirPlay 2 как Bluetooth-источник Алисы { #lite2 }

**Проверено на Станции Лайт 2 (plum, прошивка 0.369.1.50):** `shairport-sync 5.6.2`
(своя сборка: AirPlay 2, MPRIS, soxr) + `nqptp 1.2.9` + `avahi 0.8` из Entware +
[bt-proxy](bt-proxy.md). iPhone, iPad и Mac, вместе с настоящим Bluetooth-телефоном;
автозапуск — перезагрузкой. На других моделях не проверялось.

Пакет `/data/shairport` не нужен, Алиса не выключается. Через [bt-proxy](bt-proxy.md) она видит
AirPlay как подключённый Bluetooth-телефон «AirPlay» и управляет им штатно: сама останавливает
свою музыку, когда заиграл AirPlay, и ставит AirPlay на паузу, когда включает своё; «дальше»,
«пауза», «продолжи», «тише» уходят в AirPlay. Звук AirPlay идёт через штатную цепочку Алисы
(`default` → `Master` → dmix 48 кГц), так что её ответы звучат поверх музыки.

### Установка { #lite2-install }

Нужны root по SSH и [`yse`](../start/packages.md). С компьютера, одной командой:

```sh
curl -fsSL https://raw.githubusercontent.com/Marker284/yandex-station-extended/main/contrib/airplay-lite2/install.sh | sh -s -- <IP колонки> --reboot
```

[`install.sh`](https://github.com/Marker284/yandex-station-extended/blob/main/contrib/airplay-lite2/install.sh)
ставит avahi из Entware, [bt-proxy](bt-proxy.md), готовую сборку shairport-sync + nqptp.
Архив — [`contrib/packages/airplay-lite2-armhf.tar.gz`](https://github.com/Marker284/yandex-station-binaries/raw/main/packages/airplay-lite2-armhf.tar.gz).
Скрипт ставит конфиги и автозапуск, отключает D-Bus-активацию `org.bluez`.
Значение `airplay_device_id` (MAC `wlan0`) и имя хоста для avahi (`YandexLite-gen2-<deviceid>`)
вычисляются на колонке; имя можно задать явно: `AP_HOSTNAME=… sh install.sh …`.
Откат — `sh install.sh <IP> --uninstall --reboot`.

??? example "Собрать и поставить вручную"
    1. Соберите shairport-sync и nqptp в Docker —
       [`contrib/airplay-lite2/Dockerfile`](https://github.com/Marker284/yandex-station-extended/blob/main/contrib/airplay-lite2/Dockerfile).
       Кросс-сборка под `armhf` в Debian buster: glibc 2.28 не новее системной (2.30), поэтому
       бинарники работают на штатной libc и штатной `libasound`; ffmpeg (только AAC/ALAC) и
       libplist — статически, ещё 9 библиотек — в `lib/` рядом (2,4 МБ вместе с бинарниками).
       Готовый архив собран им же:

        ```sh
        cd contrib/airplay-lite2
        docker build -t lite2-ap2 .
        docker run --rm lite2-ap2 tar -C /out -cf - bin lib | \
          ssh -p 2222 root@<IP колонки> 'mkdir -p /data/opt/airplay && tar -C /data/opt/airplay -xf -'
        ```

    2. [bt-proxy](bt-proxy.md#install) и `yse install avahi-dbus-daemon`.
    3. `shairport-sync.conf` и `asoundrc` (как `.asoundrc`) из
       [`contrib/airplay-lite2/`](https://github.com/Marker284/yandex-station-extended/tree/main/contrib/airplay-lite2)
       — в `/data/opt/airplay/`; в `shairport-sync.conf` — `airplay_device_id`, MAC `wlan0` без
       двоеточий.
    4. `/opt/etc/avahi/avahi-daemon.conf` — имя хоста, которое объявляет `maind`.
       Причина описана в [разделе про avahi](../internals/gotchas.md#avahi):

        ```ini
        [server]
        host-name=YandexLite-gen2-XXXXXXXX
        allow-interfaces=wlan0
        use-ipv6=no

        [publish]
        publish-addresses=no
        publish-hinfo=no
        publish-workstation=no
        ```

    5. Автозапуск — [`S99zairplay-lite2`](https://github.com/Marker284/yandex-station-extended/blob/main/contrib/airplay-lite2/S99zairplay-lite2)
       в `/etc/init.d/` (rootfs: `mount -o remount,rw /` … `mount -o remount,ro /`).

Проверка с мака: `dns-sd -B _airplay._tcp` показывает колонку, `cat /tmp/bt-proxy.log` на
колонке — `плеер org.mpris.MediaPlayer2.ShairportSync (AirPlay)`.

### Грабли { #lite2-gotchas }

- **Звук икает дважды в секунду.** В логе (`shairport-sync -v --statistics`) раз в ~0,5 с
  `Large negative (i.e. early) sync error of -2300 frames (-0.052 seconds)`. Карта `hw:0`
  фактически играет только 48 кГц и молча принимает 44100: поток идёт на ~9% быстрее, ошибка
  набегает до порога resync (0,05 с), и shairport перескакивает.
  `audio_backend_latency_offset_in_seconds` не помогает — это дрейф, а не задержка. Лечится
  `output_rate = 48000` (shairport 5.x) или выводом через dmix на 48 кГц.
- **`deviceid=00:00:00:00:00:00` в анонсе.** `interface = "wlan0"` MAC не даёт — нужен явный
  `airplay_device_id`.
- **MPRIS всегда `Stopped`.** Статус и трек MPRIS берёт из потока метаданных:
  `metadata = { enabled = "yes"; }` обязателен, иначе Алиса не узнает, что AirPlay играет.
- **`-d` и `-j` молча выходят.** Сборка без libdaemon не демонизируется. При загрузке shairport
  иногда выходит, поднявшись раньше окружения, поэтому `S99zairplay-lite2` держит его в цикле
  перезапуска, вывод — в `/tmp/shairport.log`.
- **shairport из Entware на Лайт 2 не подходит для общего звука.** Он 64-битный со своей
  alsa-lib 1.2.11: читает `/opt/etc/asound.conf`, а не штатный `/etc/asound.conf`, и не делит
  dmix с системной 1.2.1.2 (`unable to create IPC shm instance`). Подложить ему системную
  `libasound` нельзя — ей нужна `GLIBC_2.29`, у Entware 2.27.

### Ограничения { #lite2-limits }

- Что источник исполняет «дальше» и «назад», зависит от него: команды уходят в shairport по
  MPRIS, а оттуда по каналу событий AirPlay 2.
- Громкость с iPhone и Алисы проверялась командами «тише»; двигает ли Алиса ползунок на
  iPhone, не проверялось.
- Есть YAM-плагин [Station-airplay](https://github.com/Yandex-Station-Universal-Repo/Station-airplay)
  с часами и подсветкой. С версии 1.4.4 он заявляет общий с Алисой звук на Лайт 2, Лайт,
  Станции 2, Мини, Мини 2, Мини 3 и Мини 3 Про: на Лайт 2 плагин по умолчанию забирает часы
  и подсветку, а ключ `--shared-audio` включает общий режим без своего интерфейса. В вики
  это не проверялось; плагин работает под демоном `yamd`, то есть под [старой версией
  YAM](packagemanagers.md).

## Станция 2: AirPlay 2 одним набором { #station-2-bundle }

**Проверено на Станции 2 (yandexmidi, прошивка 0.369.1.50 от 21.10.2026):**
`shairport-sync 5.6.2` (AirPlay 2) и `nqptp 1.2.9`, собраны из исходников. Схема: своя шина
D-Bus, avahi с именем хоста колонки, распорядитель звука — [почему именно
так](#station-2).

Скрипты — [`contrib/station2-media`](https://github.com/Marker284/yandex-station-extended/tree/main/contrib/station2-media).
Что в них сделано иначе:

- **Один каталог `/data/local/opt/ap2`.** Всё собрано под musl, а `patchelf` прописывает
  бинарникам интерпретатор `/data/local/opt/ap2/lib/ld-musl-aarch64.so.1` и `RUNPATH`
  `$ORIGIN/../lib`: они запускаются напрямую, без обёртки с загрузчиком и без
  `LD_LIBRARY_PATH`, который ломал бы 32-битные программы Яндекса.
- **Одна громкость с Алисой.** Звук AirPlay идёт через `softvol` на регуляторе Алисы
  `Master Playback Volume`, а `shairport-sync` двигает этот же регулятор
  (`mixer_control_name = "Master"`): сенсорная панель, голос и ползунок iPhone меняют одну
  громкость.
- **Установка за короткое окно ADB.** По ADB уходит только SSH (меньше 1 МБ), остальное — по SSH.
  На Станции 2 загрузка 15 МБ по ADB шла 100 с и обрывалась вместе с окном.
- **Сторож обновлений** `/etc/init.d/S96otaguard` на корневой ФС: переживает сброс колонки,
  подробности — ниже.

### Сборка

Docker на Linux или macOS (Apple Silicon — `colima start --arch aarch64 --vm-type vz`):

```sh
cd contrib/station2-media/build
docker run --rm --platform linux/arm64 -v "$PWD:/work" -v "$PWD/out:/out" \
  alpine:3.24 sh /work/ap2-build.sh
```

Внутри: минимальный статический ffmpeg (только `aac` и `alac`), `nqptp`, `shairport-sync` с
`--with-airplay-2`, avahi, dbus, dropbear и alsa-utils из пакетов Alpine, замыкание библиотек
и `patchelf`. Результат — `build/out/ap2/{bin,lib}`, около 14 МБ. Версии `shairport-sync` и
`nqptp` должны совпадать по интерфейсу памяти (`smi11` у обоих).

### Установка { #station-2-install }

Нужен доступ root по ADB — [шаг 1](../start/root.md).
Установщик запускают сразу, как только открылся порт `5555`:

```sh
cd contrib/station2-media
./install.sh <IP колонки>              # SSH по ADB, затем всё остальное по SSH
./install.sh <IP колонки> --ssh-only   # повторно, когда SSH уже есть
```

Что делает:

- ключ `~/.ssh/yandex_station2` и dropbear на `2222`, вход только по ключу;
- [`yandex-noupdate.sh`](../start/ssh.md#kill-ota) и сторож обновлений, оригиналы файлов —
  рядом со скриптом, в `backup/ota`;
- набор в `/data/local/opt/ap2`, автозапуск `/etc/init.d/S97ap2`;
- имя хоста для avahi берёт из mDNS колонки (`hostname` у неё другой).

На колонке: `/data/local/opt/ap2/ap2.sh start|stop|restart|status`.

### Громкость

- Регулятор `Master Playback Volume` (моно, 0–255) Алиса двигает через `set_volume.sh` →
  `amixer set Master N%`. Системный `softvol` создаёт его **без шкалы в дБ**, поэтому
  `ap2.sh start` один раз открывает свой `softvol` на этом регуляторе с пустым выходом
  (`pcm.ap2prime`): шкала появляется и держится до перезагрузки.
- Шкала выхода — 36 дБ. На системных 51 дБ четверть ползунка — почти тишина, а вся слышимая
  громкость сжата в верхнюю половину.
- `shairport-sync` идёт с `chrt -r 30`: без реального времени звук делит процессор с демонами
  Яндекса.

### Обновления

`yandex-noupdate.sh` подменяет ключ, заглушает `device_ota_update.sh` и убирает `updatesd`. На
Станции 2 есть ещё одно звено: `device_ota_update.sh` вызывает `/usr/bin/apply_packed_ota`,
который кладёт образ в `/bkupgrade/ota/yandex_io_ota.swu`, ставит
`fw_setenv boot_to_recovery 1` и перезагружает колонку в recovery. `S96otaguard` раз в 2 минуты
возвращает заглушки (эталоны — в `/etc/otaguard`), гасит `updatesd`, удаляет скачанные образы
и сбрасывает `boot_to_recovery`. Разрешить штатное обновление: `touch /data/local/allow_ota`.

### Ограничения { #station-2-limits }

- Пока играет AirPlay, медиа-демон Алисы остановлен: её плеер и голос молчат, после сессии
  возвращаются через пару секунд.
- После каждой сессии приёмник перезапускается, чтобы отпустить ALSA, — на несколько секунд
  колонка пропадает из списка AirPlay.
- В «Доме» колонка добавляется как AirPlay-динамик, но плеера и кнопок на её плитке нет:
  «Дом» при открытии плитки к колонке не обращается, а протокол MediaRemote, на котором
  работает этот плеер, в `shairport-sync` не реализован.

## Станция 2: почему это сделано именно так { #station-2 }

Три приёма, на которых держится набор выше. Разобраны в
[репозитории про Станцию 2](https://github.com/derangedabbot/yandex-station-2-airplay),
где AirPlay 2 собирается из исходников. Проверены на Станции 2; пути к демонам, порты и
способ запуска у каждой модели свои — сверяйте, прежде чем переносить на другую.

### Обратное управление: пауза, «дальше», «назад»

DACP для AirPlay 2 не работает: источник не присылает `DACP-ID` в SETUP и не публикует
`_dacp._tcp` (проверяется с мака: `dns-sd -B _dacp._tcp` — пусто). Рабочий механизм — plist
на **канал событий аудио-сессии**:

```text
POST /command RTSP/1.0
Content-Type: application/x-apple-binary-plist

{ "type": "sendMediaRemoteCommand", "modernMediaRemoteCommand": <n> }
```

Номера как у Apple: `0` play, `1` pause, `2` toggle, `3` stop, `4` next, `5` previous.
Первоисточник — обсуждение shairport-sync
[#2262](https://github.com/mikebrady/shairport-sync/discussions/2262), там же отвечает автор.

Три грабли, каждая выглядит как «механизм не работает»:

1. **Канал.** Отправлять только в событийный канал **аудио/PTP**-соединения. На канале
   `SETUP (RC)` тот же endpoint несёт protobuf MediaRemote — plist там проглатывается.
2. **Канал должен быть уже открыт** (`event_channel_fd > 0`), иначе отправлять некуда.
3. **`dbus-send` без `--print-reply`.** Клиент пишет вызов и сразу закрывает соединение —
   команда молча отменяется, exit code 0, в логе пусто. На нашей musl/Alpine-сборке это
   воспроизводится всегда; на Debian и Raspberry Pi OS автор shairport-sync такого не видит —
   то есть это особенность окружения, но флаг ставить всё равно безвредно.

В `development` (5.6+) механизм уже в апстриме: `remote/remote.c`, `remote_simple_command()`
и `ap2_event_send_simple_modern_media_remote_command()`. Для `4.3.7` из этого рецепта патч
придётся портировать; у нас проверено на 5.5.1 (свой патч,
`scripts/build/airplay2/remote-control.patch`) и на 5.7-dev (апстрим, без патча).

### Арбитраж звука по TCP-сессии

`maind --mediad` держит `pcmC0D0p` постоянно, поэтому приёмник получает `EBUSY`: AirPlay
«подключился», звука нет. Определять «играет» по владению ALSA **нельзя** — устройством владеет
медиа-демон, признак всегда ложный, и круг замыкается: скрипт ждёт приёмник, приёмник ждёт скрипт.
Признак — **ESTABLISHED-соединение на порт приёмника**
(`/proc/net/tcp`, `/proc/net/tcp6`, состояние `01`).

Порт зависит от версии: до 5.6 AirPlay 2 всегда слушал 7000 (`1B58`) и не смотрел на `port` из
конфига, в 5.6+ берётся значение из `shairport-sync.conf` (у нас `5000`, `1388`). Проверять оба,
иначе после обновления приёмника сессия не находится и звук держит медиа-демон.

Готовый распорядитель — [`contrib/audio-owner.sh`](https://github.com/Marker284/yandex-station-extended/blob/main/contrib/audio-owner.sh):
при сессии гасит медиа-демон (в цикле — супервизор поднимает его обратно), после сессии
перезапускает приёмник, чтобы тот отпустил ALSA, и поднимает демон заново. Сверху вынесены
`MEDIAD_BIN`, `AP_PORT_7000`, `AP_PORT_CONF`, каталог приёмника и подсветка — под Мини 3 их надо
сверить.

### Автозапуск и звук

- **Автозапуск не по номеру в init.d.** Скрипт ждёт появления `/data` и `/dev/snd`, и только
  потом поднимает шину D-Bus, avahi, приёмник и распорядителя: иначе приёмник стартует раньше
  звуковой карты.
- **Свой `ALSA_CONFIG_PATH`.** Системный `alsa.conf` тянет 32-битные плагины, и musl-бинарник
  падает с `Exec format error`.
- **mDNS рядом с `maind`** — [свой avahi рядом с maind](../internals/gotchas.md#avahi).
  На Станции 2 хватило того, что avahi получает ровно то имя хоста, которое публикует `maind`.

## Откат { #rollback }

| Что ставили | Как убрать |
|---|---|
| [Station AirPlay](#station-airplay) | `station-airplay-service disable`, затем `yam remove skrashevich/station-airplay` |
| [Ручной набор для Миди](#station-midi) | остановить `shairport-sync`, `nqptp`, `avahi-daemon`; удалить `/etc/init.d/S98airplay`, `airplay.sh`, `/opt/etc/shairport-sync.conf`, `/opt/etc/asound.conf`; при желании `opkg remove shairport-sync-openssl nqptp avahi-dbus-daemon dbus` |
| [Починку готового пакета](#fix) | `./contrib/yandex-station-airplay-fix.sh <IP>:5555 --uninstall` — хуки снимаются, возвращается оригинальный `airplayd` |
| [Набор для Лайт 2](#lite2) | тем же установщиком: `curl -fsSL https://raw.githubusercontent.com/Marker284/yandex-station-extended/main/contrib/airplay-lite2/install.sh \| sh -s -- <IP> --uninstall --reboot` |
| [Набор для Станции 2](#station-2-bundle) | `./install.sh <IP> --uninstall --reboot` из клона репозитория, каталог `contrib/station2-media`; сторож обновлений `/etc/init.d/S96otaguard` удаляется отдельно, а штатные обновления возвращает `sh /data/opt/yandex-noupdate.sh restore` |

## Станция Лайт 1 (Micro): AirPlay 2 самостоятельным приёмником { #lite1 }

**Проверено на Станции Лайт (`yandexmicro`, device-tree `Yandex Station Micro`, усилитель `tas5825m`, ядро 4.9.68, userland armhf):** `shairport-sync 5.6.2` + `nqptp` + `avahi 0.8` из Entware. Готовая armhf-сборка для Лайт 2 ([`contrib/packages/airplay-lite2-armhf.tar.gz`](https://github.com/Marker284/yandex-station-binaries/raw/main/packages/airplay-lite2-armhf.tar.gz)) запускается на Лайт 1 без пересборки: userland и `libasound` те же (armhf, glibc 2.30). Звук идёт через штатную цепочку `default` → dmix 48 кГц, ответы Алисы звучат поверх музыки.

Пакет `/data/shairport` не нужен. В отличие от Лайт 2, [bt-proxy](bt-proxy.md) подключить
**нельзя**: в `maind` на Micro нет classic-Bluetooth-аудио (`strings maind` даёт `There is no
bluetooth impl yet`, присутствует только `BluezBLEImpl`). Алиса не видит AirPlay как
Bluetooth-телефон и не ставит его на паузу сама — AirPlay играет самостоятельно.

### Отличия от Лайт 2

- **avahi `host-name` = имя, которое публикует `maind`** (`yandexmicro-<deviceid>`, где `deviceid`
  из `/proc/cmdline`, параметр `androidboot.deviceid=…`), и **`publish-addresses=no`**. A-запись для
  этого имени отдаёт `maind`, а `_airplay._tcp`/`_raop._tcp` публикует avahi. Уникальное имя хоста
  или `publish-addresses=yes` отправляют avahi в бесконечную спираль переименований (из-за отражения
  mDNS-мультикаста в сети), и сервис не резолвится: устройство видно в списке AirPlay, но телефон не
  узнаёт его адрес и не подключается.
- **`output_rate = 48000`** в `shairport-sync.conf`: карта `hw:0` играет только 48 кГц, 44100
  принимает молча и дрейфует (иканье примерно раз в 0,5 с).
- **`airplay_device_id`** — MAC `wlan0` без двоеточий (`interface = "wlan0"` его не подставляет).

??? warning "Автозапуск: Entware-dbus и устаревший сокет"
    avahi из Entware подключается к Entware-`dbus` по `/opt/var/run/dbus/system_bus_socket`. Этот
    путь лежит на разделе `/data` и переживает перезагрузку, а процесс `dbus-daemon` — нет. Скрипт
    автозапуска должен проверять **процесс** `dbus-daemon` (например, по `/opt/bin/dbus-daemon` в
    `/proc/*/cmdline`), а не наличие сокет-файла. Иначе после загрузки `dbus` не стартует, avahi
    падает с `Connection refused`, и AirPlay не публикуется — порт 7000 открыт, но устройства в сети
    нет.
