# YouTube Music голосом, с телефона и из браузера

!!! info ""
    Текст на странице сгенерирован в основном с помощью ИИ, идёт работа над переписыванием
    статей руками.

[ytm-alice](https://github.com/SPAWNRYS-ban/ytm-alice) играет YouTube Music на самой колонке:
«Алиса, включи на ютубе …», веб-панель в браузере и трансляция из приложения YouTube Music
на телефоне. Компьютер и вход в Google не нужны, лайки и плейлисты — по желанию. Штатная
Алиса и кнопка паузы продолжают работать.

**Проверено на:** Станция Мини 2 (`yandexmini_2`), quasar 3.21, ytm-alice 0.7.2-hotfix и сборка
из ветки `main`, YAM 0.2.5, ноябрь 2026. Станцию Лайт 1 (`yandexmicro`) проверял автор проекта.
Пакетов под другие модели нет.

## Что понадобится { #requirements }

- root и SSH на колонке — [получение root](../start/index.md#root-by-model), [SSH](../start/ssh.md);
- YAM 0.2.x на колонке — [проект YAM](https://github.com/nyakokitsu/yam), установщик из
  его README;
- около 20 МБ свободного места в разделе данных;
- доступ колонки к YouTube. Если провайдер его режет, нужен обход на роутере или
  [alice-zapret2](https://github.com/lr1ne/alice-zapret2).

## Установка { #install }

1. Скачайте из [последнего релиза](https://github.com/SPAWNRYS-ban/ytm-alice/releases/latest)
   пакет для своей модели и файл с его суммой:

    | Модель | Пакет |
    |---|---|
    | Станция Лайт 1 | `ytm-alice-<версия>-yandexmicro.yampkg` |
    | Станция Мини 2 | `ytm-alice-<версия>-yandexmini_2.yampkg` |

2. Сверьте сумму:

    ```sh
    sha256sum -c ytm-alice-0.7.2-hotfix-yandexmini_2.yampkg.sha256
    ```

3. Скопируйте пакет на колонку:

    ```sh
    scp -P 2222 ytm-alice-0.7.2-hotfix-yandexmini_2.yampkg root@<IP колонки>:/data/tmp/
    ```

4. На колонке установите пакет и включите автозапуск:

    ```sh
    yam install --yes /data/tmp/ytm-alice-0.7.2-hotfix-yandexmini_2.yampkg
    /data/yam/bin/ytm-alice daemon install
    rm /data/tmp/ytm-alice-*.yampkg
    ```

5. Проверьте, что сервис отвечает:

    ```sh
    ytm-alice web status
    ```

    В выводе — адрес веб-панели, `http://<IP колонки>`.

Обновление — те же шаги с новым пакетом. Перед установкой остановите сервис командой
`ytm-alice daemon stop`. Очередь и вход в аккаунт сохраняются.

## Использование { #usage }

### Голосом { #voice }

| Фраза | Что происходит |
|---|---|
| «Алиса, включи на ютубе X», «поставь в ютубе X» | поиск и воспроизведение |
| «Алиса, включи песню X», «поставь трек X» | то же без слова «ютуб» |
| «Алиса, поставь альбом X» / «плейлист X» | альбом или плейлист |
| «Алиса, включи мои лайки» | понравившиеся, нужен вход в аккаунт |
| «Алиса, пауза / продолжи / следующий трек / предыдущий трек / стоп» | управление |
| «Алиса, что сейчас играет» | название трека |

Перед треком Алиса говорит «Включаю». Отключается командой `ytm-alice announce-off`.

### Веб-панель { #web }

Откройте `http://<IP колонки>` в браузере любого устройства в той же сети. В панели — поиск,
очередь и управление воспроизведением. Для лайков и личных плейлистов импортируйте cookies
YouTube в настройках панели, инструкция по экспорту — там же. Поиск и воспроизведение
работают и без аккаунта.

### С телефона { #cast }

Колонка видна в приложении YouTube Music как телевизор:

1. Подключите телефон к той же сети Wi-Fi, что и колонку.
2. Нажмите в приложении значок трансляции и выберите колонку.

С телефона работают очередь, пауза, переключение треков и громкость. Колонка отвечает на
поиск устройств по SSDP и принимает подключение на порту `8008`. Имя в списке устройств
задаёт переменная `YTM_ALICE_CAST_NAME`, выключает приём `YTM_ALICE_CAST=0`.

Трансляция есть в ветке `main` проекта, в релизе 0.7.2-hotfix её нет.

### С консоли { #cli }

```sh
ytm-alice play "Daft Punk Get Lucky"
ytm-alice search "ambient"
ytm-alice select 2
ytm-alice pause
ytm-alice next
ytm-alice status
```

Полный список команд и клиент для компьютера — в
[документации CLI](https://github.com/SPAWNRYS-ban/ytm-alice/blob/main/docs/CLI.md) проекта.

## Ограничения { #limits }

- **YouTube отвечает 429 на общих IP.** Если провайдер выпускает абонентов через общий адрес
  (CGNAT), после нескольких переключений трека YouTube перестаёт отдавать потоки на время
  от минут до часов. Колонка показывает «трек недоступен». Помогает выделенный IP у
  провайдера или ожидание.
- **Перемотки в 0.7.2-hotfix нет:** `ytm-alice seek` отвечает, что штатный плеер её не
  поддерживает. Перемотка с телефона тоже не работает.
- **Веб-панель без пароля.** Ею может управлять любой в локальной сети. Не открывайте её
  в интернет пробросом порта на роутере.
- При установке перезапускается Bluetooth колонки: его службы переходят на отдельную
  шину D-Bus.
- После конца очереди трансляции с телефона похожие треки не подбираются.
- **Прошивки без `AliceCapability`.** Через этот механизм ytm-alice отменяет ответ Алисы и
  говорит «Включаю». Если его нет, Алиса на каждую перехваченную команду говорит, что видео
  не поддерживается или нужна подписка, хотя трек включается. Проверить:
  `grep -c AliceCapability /system/vendor/quasar/maind` — `0` значит, механизма нет. Для
  JBL Link Portable с прошивкой 2021 года есть
  [патч ytm-alice](https://github.com/lemeshovich/jbl-link-portable-hackalice/blob/main/docs/ru/09-ytm-alice-port.md),
  на других моделях он не проверялся.

### Станция Лайт 2 (`plum`), прошивка `0.380`: перехват через лог `maind` решение подготовлено GLM 5.3

На `0.380` `ytm-alice` голос не перехватывает: `voiceLoop` ждёт события состояния Алисы
(`253=3`) в TCP `127.0.0.1:9875`, а `aliced` их внешним TCP-подключениям не рассылает. На новое
соединение приходят только манифест (`253=207`, 749 байт) и wake-события
`ActivationSpotterCapability` (`253=210`, 52 байта); при голосовых командах и TTS — ни одного
`253=3`. Подписка `rpc(20, pb(1,"AliceCapability"))` и `vocalize` ничего не меняют: TTS
озвучивается, событий в TCP нет. Проверка `grep -c AliceCapability /system/vendor/quasar/maind`
на этой прошивке даёт 282, то есть по строке она не показательна — отсутствие механизма видно
только по отсутствию событий.

Обход — наблюдатель за логом `maind`:

- финальное распознавание пишется в `/data/quasar/daemons_logs/maind.log` строкой
  `alice_state_machine.cpp:428] onRequestStateChanged: LISTENING, recognizedPhrase='<фраза>'`.
  В замерах до `onTtsStarted`/`SPEAKING` проходит 0,79–1,1 с, `BUSY` наступает через ~4 мс после
  строки — окно для отмены есть;
- `/data/opt/bin/ytm-voice-watch.sh` раз в ~0,1 с сравнивает размер лога (`wc -c`); при росте
  дочитывает хвост, вырезает фразу из `recognizedPhrase='…'` и запускает
  `/data/yam/bin/ytm-alice voice "<фраза>"` — тот шлёт `cancelDialog()`, ждёт 120 мс и запускает трек;
- кадр отмены `rpc(8, pi(1,3))` (`CANCEL_DIALOG`) срабатывает и в состоянии `BUSY`: в логе
  `alice_capability.cpp:2849 cancelDialog` → `Sending cancel proto event` → `IDLE` через ~10 мс;
- фильтр фраз: музыкальные («youtube» в любом регистре, «ютуб», «поставь …»,
  «включи песню/трек/…») перехватываются всегда; остальные («стоп», «пауза», «что играет»)
  — только если `ytm-alice --json status` показывает `playing|paused|buffering|error`, иначе
  наблюдатель отвечал бы за Алису на обычные вопросы. В busybox `grep` нет регистронезависимого
  поиска по кириллице, поэтому «ютуб» перечислен вариантами: «ютуб», «Ютуб», «ЮТУБ».
  Кириллица в скрипте (UTF-8) работает, `tr 'А-Я' 'а-я'` — нет;
- из утилит на колонке (busybox 1.31) нужны только `wc`, `tail`, `head`, `grep`, `sed`, `sleep`
  с дробной секундой; `nc`, `timeout`, `stat` на колонке отсутствуют;
- автозапуск — `/etc/init.d/S99zytm-voice-watch` (имя после `S99zytm-alice`, `rcS` запускает
  `S??*` по порядку). Корень на колонке `ro`: перед записью `mount -o remount,rw /`, после —
  `mount -o remount,ro /`.

__Подводный камень: отмена иногда теряется.__ Встроенный `cancelDialog()` в `ytm-alice` 0.7.8
открывает новое TCP-соединение к 9875, пишет кадр отмены и сразу закрывает сокет. `aliced` на
каждое новое соединение шлёт 749-байтный манифест, сокет его не читает, и `close()` с
непрочитанными данными в приёмном буфере уходит RST — кадр отмены иногда не доходит. В
`maind.log` это выглядит так:

```
[ipc] [warning] [asio_channel.cpp:131] <Server.Channel:aliced:9875:49064 0xef9018e0>: async read data: 0 bytes: Error(asio.system:104; Connection reset by peer)
```

— и в такой попытке Алиса успевает сказать «Воспроизведение видео не поддерживается на данном
устройстве». Лечится отдельным хелпером `/data/opt/bin/ytm-cancel` (Go, статический `linux/arm64`,
~2,5 МБ): шлёт тот же кадр `rpc(8,{1:3})`, но после отправки ~400 мс вычитывает входящие кадры
в `/dev/null` и закрывается чисто (FIN). Наблюдатель на каждую фразу запускает `ytm-cancel`, а
следом `ytm-alice voice "<фраза>"`. После этого ответ Алисы на перехваченные команды не
проскакивает: в логе `stopConversation` → `cancelDialog` через ~70 мс после строки распознавания,
`Connection reset` нет. Хелпер собирается на ПК (на колонке Go нет):

```
GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w" -o ytm-cancel ytm-cancel.go
```

Сборка проверена Go 1.24.6; на колонку бинарник кладётся в `/data/opt/bin/` (удобно через `adb push`
в `/data`, затем `chmod 755`).

__Установка.__

```
# бинарник ytm-cancel и скрипты — на ПК, adb push в /data (например, /data/tmp), затем на колонке:
chmod 755 /data/tmp/ytm-voice-watch.sh /data/tmp/ytm-cancel
mv /data/tmp/ytm-voice-watch.sh /data/tmp/ytm-cancel /data/opt/bin/
mount -o remount,rw /
cp /data/tmp/S99zytm-voice-watch /etc/init.d/S99zytm-voice-watch
chmod 755 /etc/init.d/S99zytm-voice-watch
mount -o remount,ro /
/etc/init.d/S99zytm-voice-watch start
```

Проверка: сказать «Алиса, включи на ютубе …» — трек запускается, Алиса не отвечает. В
`/tmp/ytm-voice-watch.log` появляются строки `phrase: …` и `voice rc=0 …`, в `maind.log` —
`cancelDialog`. Логика проверяется и без голоса: дописать в копию лога строку
`onRequestStateChanged: LISTENING, recognizedPhrase='Включи на ютубе …'` и запустить скрипт с
`YTM_VOICE_WATCH_MAIND=/tmp/test-maind.log YTM_VOICE_WATCH_LOG=/tmp/test-watch.log
YTM_VOICE_WATCH_PID=/tmp/test-watch.pid`.

Откат: `/etc/init.d/S99zytm-voice-watch stop`; удалить `/data/opt/bin/ytm-voice-watch.sh`,
`/data/opt/bin/ytm-cancel` и `/etc/init.d/S99zytm-voice-watch` (с `remount,rw` → `remount,ro`).

Ограничения: способ проверен только на Лайт 2 (`plum`) с прошивкой
`0.380.1.18.4961626368.20261217.144`; на других моделях и прошивках не проверялся. Он завязан на
точный формат строки `onRequestStateChanged: LISTENING, recognizedPhrase='…'` в `maind.log` —
если прошивка изменит лог, поправить `grep` в скрипте. Перехватывается только финальная фраза
(частичные распознавания не используются).

__Файлы.__

`/data/opt/bin/ytm-voice-watch.sh`:

```sh
#!/bin/sh
# ytm-voice-watch — голосовой перехват ytm-alice по логу распознавания aliced.
#
# Прошивка 0.380.x больше не рассылает события состояния Алисы (253=3) в TCP
# 127.0.0.1:9875, поэтому voiceLoop внутри ytm-alice их не видит. Здесь фраза
# берётся из maind.log (строка финального распознавания) и передаётся в
# `ytm-alice voice "<фраза>"` — он делает cancelDialog и запускает трек.
#
# Отмену дополнительно шлёт ytm-cancel: встроенный cancelDialog() в ytm-alice
# закрывает сокет с непрочитанным манифестом (RST) и кадр отмены иногда
# теряется; ytm-cancel вычитывает входящее перед закрытием.
#
# Пути можно переопределить переменными окружения (для тестов).

LOG="${YTM_VOICE_WATCH_MAIND:-/data/quasar/daemons_logs/maind.log}"
AL="${YTM_VOICE_WATCH_AL:-/data/yam/bin/ytm-alice}"
CANCEL="${YTM_VOICE_WATCH_CANCEL:-/data/opt/bin/ytm-cancel}"
WLOG="${YTM_VOICE_WATCH_LOG:-/tmp/ytm-voice-watch.log}"
PIDFILE="${YTM_VOICE_WATCH_PID:-/tmp/ytm-voice-watch.pid}"

echo $$ > "$PIDFILE"

note() { echo "$(date '+%H:%M:%S') u=$(cut -d' ' -f1 /proc/uptime 2>/dev/null) $*" >> "$WLOG"; }

# Похоже ли на музыкальную команду, которую можно исполнить и без Алисы:
# «включи на ютубе …», «включи на youtube …», «поставь …», «включи песню …».
# Нужно только для случая, когда плеер молчит (иначе слово «стоп»/«пауза»
# перехватывало бы обычный ответ Алисы).
looks_music() {
  printf '%s\n' "$1" | grep -qi 'youtube' && return 0
  printf '%s\n' "$1" | grep -qF -e 'ютуб' -e 'Ютуб' -e 'ЮТУБ' && return 0
  case "$1" in
    Поставь\ *|поставь\ *) return 0 ;;
  esac
  printf '%s\n' "$1" | grep -qE '^(Включи|включи) (песню|трек|композицию|музыку|альбом|плейлист) ' && return 0
  return 1
}

# Плеер ytm-alice сейчас что-то играет/на паузе/грузит/в ошибке?
active_player() {
  st=$("$AL" --json status 2>/dev/null | sed -n 's/.*"status":"\([a-z]*\)".*/\1/p' | head -1)
  case "$st" in
    playing|paused|buffering|error) return 0 ;;
  esac
  return 1
}

sz=0
[ -f "$LOG" ] && sz=$(wc -c < "$LOG" 2>/dev/null)
case "$sz" in ''|*[!0-9]*) sz=0 ;; esac

while :; do
  ns=$(wc -c < "$LOG" 2>/dev/null)
  case "$ns" in ''|*[!0-9]*) sleep 0.2; continue ;; esac
  # ротация/усечение файла — читаем новый файл с начала
  if [ "$ns" -lt "$sz" ]; then sz=0; fi
  if [ "$ns" -gt "$sz" ]; then
    tail -c +$((sz + 1)) "$LOG" 2>/dev/null | head -c $((ns - sz)) | \
      grep -a 'onRequestStateChanged: LISTENING, recognizedPhrase=' | \
      while IFS= read -r line; do
        q="'"
        p=${line#*recognizedPhrase=$q}
        p=${p%%$q*}
        [ -n "$p" ] || continue
        note "phrase: $p"
        if looks_music "$p" || active_player; then
          [ -x "$CANCEL" ] && ( "$CANCEL" >/dev/null 2>&1 ) &
          ( "$AL" voice "$p" >> "$WLOG" 2>&1; note "voice rc=$? phrase: $p" ) &
        else
          note "skip: не музыкальная команда и плеер не активен"
        fi
      done
    sz=$ns
  fi
  sleep 0.1
done
```

`/etc/init.d/S99zytm-voice-watch`:

```sh
#!/bin/sh
# S99zytm-voice-watch — автозапуск ytm-voice-watch (голосовой перехват ytm-alice).
# Ставится в /etc/init.d на Станции; после перезагрузки поднимается rcS.
W=/data/opt/bin/ytm-voice-watch.sh
PID=/tmp/ytm-voice-watch.pid

start() {
  [ -x "$W" ] || { echo "$0: нет $W" >&2; return 1; }
  if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then return 0; fi
  rm -f "$PID"
  setsid nohup sh "$W" </dev/null >/dev/null 2>&1 &
}
stop() {
  [ -f "$PID" ] && kill "$(cat "$PID")" 2>/dev/null
  rm -f "$PID"
}
case "${1:-}" in
  start) start ;;
  stop) stop ;;
  restart) stop; sleep 1; start ;;
esac
exit 0
```

`/data/opt/bin/ytm-cancel` (исходник `ytm-cancel.go`, сборка — выше):

```go
// ytm-cancel — надёжная отмена диалога Алисы для ytm-alice на прошивке 0.380.
//
// ytm-alice 0.7.8 в cancelDialog() открывает TCP к aliced:9875, пишет кадр
// отмены и сразу закрывает сокет. aliced на каждое новое соединение шлёт
// манифест (749 байт), который этот сокет не читает: close() с непрочитанными
// данными в приёмном буфере уходит RST, и кадр отмены иногда теряется
// (в maind.log: asio_channel.cpp:131 ... Connection reset by peer).
//
// Здесь то же самое, но соединение после отправки кадра ещё немного живёт,
// а входящие кадры вычитываются в /dev/null — закрытие чистое (FIN).
package main

import (
	"encoding/binary"
	"encoding/json"
	"fmt"
	"io"
	"net"
	"os"
	"time"
)

func pv(v uint64) []byte        { return binary.AppendUvarint(nil, v) }
func pi(k int, v uint64) []byte { return append(pv(uint64(k)<<3), pv(v)...) }
func pb(k int, v []byte) []byte {
	b := append(pv(uint64(k)<<3|2), pv(uint64(len(v)))...)
	return append(b, v...)
}
func cat(parts ...[]byte) []byte {
	var b []byte
	for _, p := range parts {
		b = append(b, p...)
	}
	return b
}

// ipcAddress повторяет ytm-alice: порт aliced из quasar.cfg, иначе 9875.
func ipcAddress() string {
	raw, err := os.ReadFile("/system/vendor/quasar/quasar.cfg")
	if err != nil {
		return "127.0.0.1:9875"
	}
	var conf map[string]json.RawMessage
	var alice struct {
		Port int `json:"port"`
	}
	if json.Unmarshal(raw, &conf) == nil && json.Unmarshal(conf["aliced"], &alice) == nil && alice.Port > 0 {
		return "127.0.0.1:" + fmt.Sprint(alice.Port)
	}
	return "127.0.0.1:9875"
}

// cancelDialog: directive=8 (AliceCapabilityMethod), field1=3 (CANCEL_DIALOG).
func cancelFrame() []byte {
	return cat(pb(252, cat(pb(7, []byte("AliceCapability")), pb(8, pi(1, 3)))), pi(253, 210))
}

func main() {
	addr := ipcAddress()
	drain := 400 * time.Millisecond
	c, err := net.DialTimeout("tcp", addr, 2*time.Second)
	if err != nil {
		fmt.Fprintln(os.Stderr, "dial:", err)
		os.Exit(1)
	}
	frame := cancelFrame()
	h := make([]byte, 4)
	binary.LittleEndian.PutUint32(h, uint32(len(frame)))
	c.SetWriteDeadline(time.Now().Add(2 * time.Second))
	if _, err := c.Write(cat(h, frame)); err != nil {
		c.Close()
		fmt.Fprintln(os.Stderr, "write:", err)
		os.Exit(1)
	}
	// Keep the socket open and drain incoming frames (manifest, events) so
	// close() sends FIN instead of RST and the cancel frame is not lost.
	c.SetReadDeadline(time.Now().Add(drain))
	io.Copy(io.Discard, c)
	c.Close()
}
```


## Откат { #rollback }

1. Снимите автозапуск и медиаслой:

    ```sh
    /data/yam/bin/ytm-alice daemon uninstall
    ```

2. Удалите пакет:

    ```sh
    yam remove local/ytm-alice
    ```

3. Перезагрузите колонку: `reboot`.

Первая команда убирает оба скрипта автозапуска из `/etc/init.d` и возвращает штатный
Bluetooth.

## Как это работает { #how }

| Часть | Что делает |
|---|---|
| `ytm-alice serve` | сервис: поиск через API YouTube Music, очередь, веб-панель, команды |
| `ytm-alice-player` | плеер на штатном GStreamer прошивки, громкость общая с Алисой |
| `bt-proxy` | показывает плеер Алисе как Bluetooth-источник, поэтому работают кнопка и «пауза» |
| голос | сервис читает распознанные Алисой фразы и сам выполняет музыкальные команды |
| трансляция | DIAL и протокол YouTube Lounge, как у смарт-ТВ |

Медиаслой `bt-proxy` описан в рецепте [Плееры как Bluetooth](bt-proxy.md).
