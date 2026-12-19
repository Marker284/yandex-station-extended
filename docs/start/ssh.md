# Шаг 2. SSH и отключение обновлений

!!! info ""
    Текст на странице сгенерирован в основном с помощью ИИ, идёт работа над переписыванием
    статей руками.

Делается сразу после шага 1 — [подмены DNS](root.md) или способа с сертификатом
для [Лайт 2](retail-ca.md) и [Мини 3](retail-ca-mini3.md), — пока работает ADB. Результат:

Незнакомые слова разобраны в [словаре](../glossary.md).

- обновления от Яндекса больше не ставятся — root не пропадёт;
- SSH на порту **2222** поднимается при каждой загрузке (ADB остаётся запасным входом).

!!! danger "В данной инструкции некоторые значения являются плейсхолдерами"
    К примеру, `АЙПИ.АДРЕС.ЯНДЕКС.СТАНЦИИ` должен быть заменён на IP адрес вашей яндекс станции.

Для JBL Link Portable с Алисой используйте [отдельную инструкцию](root-jbl-link-portable.md).
На её Yocto-прошивке другие маркеры ADB и автозапуск через systemd; команды
для корня Buildroot с этой страницы к ней не относятся.

## 1. Закрепите сетевой ADB { #perm-adb }

Прошивка поднимает `adbd` на порту **5555**, если при загрузке находит в `/data/quasar`
маркеры `activate_adb_quasmodrom` и `activate_network_adb` (см.
[Архитектуру прошивки](../internals/architecture.md)). После root они уже есть, но сброс
настроек или обновление их удаляют — `chattr +i` защищает файлы от удаления:

```sh
adb shell 'mkdir -p /data/quasar &&
  touch /data/quasar/activate_adb_quasmodrom /data/quasar/activate_network_adb &&
  chattr +i /data/quasar/activate_adb_quasmodrom /data/quasar/activate_network_adb'
```

Проверка после перезагрузки колонки:

```sh
adb connect АЙПИ.АДРЕС.ЯНДЕКС.СТАНЦИИ:5555   # IP вашей колонки
adb devices
```

Постоянным входом считайте SSH, его ставят [ниже на этой странице](#dropbear). ADB
оставляйте запасным: на части моделей маркеры живут не всегда.

??? note "Маркеры на Мини 2, Мини 3 и Мини 3 Про"
    **Мини 2: `chattr +i` выдерживает деактивацию ADB настоящим облаком** — проверено
    2026-11-06 на `0.369.1.46.4778262943.20261013.299` (свой сервер обновлений). После
    возврата настоящего DNS первая же синхронизация присылает деактивацию, но с
    защищёнными маркерами она не срабатывает: файл нельзя удалить, и прошивка оставляет
    `adbd` работать — `/data/quasar/quasar_adb.log`:

    ```text
    17:35:52 Set network flag for adb
    17:35:52 Activate adb by quasmodrom config
    17:35:54 Reset network flag for adb
    17:35:54 Deactivate adb by quasmodrom config
    17:35:54 Activation file /data/quasar/activate_adb_quasmodrom exist. adb still activated
    ```

    ADB остался доступен после возврата DNS и трёх перезагрузок на настоящем облаке.
    Настоящий ответ несёт обе директивы сразу: activate — первым, через две секунды
    deactivate.

    На Мини 3 Про с прошивкой `.50` корень после перезагрузки откатывается, и маркеры
    не сохраняются. На заводской factory-12 они называются иначе —
    `/data/quasar_activate_*`, через подчёркивание, см.
    [страницу модели](../devices/station-mini3-pro.md#factory-12).

    На Миди с заводской factory-6 маркеры тоже через подчёркивание, и `chattr +i` на них
    выдерживает ту же команду `deactivate`, запущенную вручную — см.
    [её страницу](../devices/station-midi.md#factory-6-adb).

    **На Станции 3 (orion) маркеры тоже через подчёркивание** —
    `/data/quasar_activate_adb_quasmodrom` и `/data/quasar_activate_network_adb`,
    **без** вложенной папки `/data/quasar/`; путь из команды выше для неё не рабочий.
    Подтверждено чтением самого `adb_options.inc` на устройстве (пути в нём прописаны
    жёстко, через подчёркивание, независимо от версии прошивки) и живым тестом с
    перезагрузкой — `chattr +i` держит маркеры и на заводской `factory-13`, и на retail
    `0.372.1.21`. Правильная команда для Orion:

    ```sh
    adb shell 'touch /data/quasar_activate_adb_quasmodrom /data/quasar_activate_network_adb &&
      chattr +i /data/quasar_activate_adb_quasmodrom /data/quasar_activate_network_adb'
    ```

    На Мини 3 после возврата DNS настоящий Яндекс присылает конфиг без `adbd`, и прошивка
    сама вызывает `activate_adb.sh … deactivate` — подробнее в
    [разделе про возврат DNS](retail-ca-mini3.md#adb-after-dns). Держит ли `chattr +i`
    маркеры в этом случае, на устройстве не проверялось.

## 2. Отключите обновления { #kill-ota }

!!! note "Выполняйте команду из корня репозитория"
    Скрипт `contrib/yandex-noupdate.sh` копируется с компьютера. Если текущий каталог в
    терминале другой, `adb push` не найдёт файл и колонка выдаст ошибку
    `can't open '/data/opt/yandex-noupdate.sh'`.
    Перед выполнением перейдите в корень клонированного [репозитория](https://github.com/Marker284/yandex-station-extended).

```sh
adb push contrib/yandex-noupdate.sh /data/opt/yandex-noupdate.sh
adb shell sh /data/opt/yandex-noupdate.sh
adb shell reboot
```

Проверка после перезагрузки:

```sh
adb shell sh /data/opt/yandex-noupdate.sh status
```

```text
launch.json : updatesd убран
applier     : заглушён
ota key     : подменён
```

!!! warning "Резервная копия лежит на колонке и пропадёт при сбросе"
    Скрипт сохраняет оригиналы трёх системных файлов в `/data/opt/backup` и без удачной
    копии ничего не правит. Но сам каталог живёт на колонке: сразу после запуска скрипта
    заберите его к себе командой `adb pull /data/opt/backup ./backup-колонки`.
    
    Если выполняете команду из под windows конечная команда должна иметь вид 
    `adb pull/data/opt/backup     <название папки>`.
Вернуть всё в исходное состояние:
`sh /data/opt/yandex-noupdate.sh restore` (оригиналы лежат в `/data/opt/backup`).

!!! note "`updatesd ПРИСУТСТВУЕТ` после скрипта"
    На сборках без роли `--platformd` (Миди factory-6) скрипт не меняет `launch.json`:
    проверка результата ищет `--platformd`. Ключ и заглушка при этом ставятся — см.
    [страницу Миди](../devices/station-midi.md#factory-6-ota).

??? info "Что делает скрипт"
    Все правки — в `/system/vendor/quasar/` (rootfs временно перемонтируется в `rw`):

    1. `ota_script.pub` заменяется чужим ключом — любой OTA-пакет не проходит проверку подписи.
       Это главная защита.
    2. `device_ota_update.sh` заменяется заглушкой.
    3. Из `launch.json` убирается демон `maind --updatesd` (с проверкой результата: если правка
       не удалась, файл остаётся исходным, а защита держится на пунктах 1–2).

## 3. Поставьте SSH (Dropbear) { #dropbear }

Скомпилированный бинарный файл ssh-сервера dropbear лежит в [репозитории](https://github.com/Marker284/yandex-station-binaries/tree/main/bin)

```sh
adb shell mkdir -p /data/opt/bin /data/opt/etc/dropbear
adb push contrib/bin/dropbear contrib/bin/dropbearkey /data/opt/bin/
adb shell chmod +x /data/opt/bin/dropbear /data/opt/bin/dropbearkey
adb shell /data/opt/bin/dropbearkey -t ed25519 -f /data/opt/etc/dropbear/hk_ed25519
```

Скрипт автозапуска (обычно)находится тут: `/etc/init.d/S99zdropbear`

Он запускается после скрипта `/etc/init.d/S99quasar`, 
который поднимает adb-сервер как запасной доступ

Сам скрипт автозапуска dropbear можно установить на колонку следущим образом:

1. Будучи подключенными к своей колонке (через команду `adb connect`), выполните команду `adb shell`

2.Вставьте следущее в терминал.
```sh
mount -o remount,rw /
cat > /etc/init.d/S99zdropbear <<'EOF'
#!/bin/sh
# Autostart dropbear SSH on :2222 (delete this file to remove).
DB=/data/opt/bin/dropbear
DIR=/data/opt/etc/dropbear
HK=$DIR/hk_ed25519
LOG=$DIR/dropbear.log
start() {
  [ -x "$DB" ] || { echo "$(date) no $DB" >> "$LOG"; return 1; }
  # host key lost (e.g. /data wiped) -> make a new one
  [ -s "$HK" ] || /data/opt/bin/dropbearkey -t ed25519 -f "$HK" >> "$LOG" 2>&1 || return 1
  pidof dropbear >/dev/null 2>&1 && return 0
  # -B: root has an empty password, without it dropbear refuses the login.
  # This build has no syslog: its messages go to stderr, i.e. to $LOG (no -E flag here).
  "$DB" -r "$HK" -p 2222 -B 2>>"$LOG"
}
case "$1" in
  start)   start ;;
  stop)    killall dropbear 2>/dev/null ;;
  restart) killall dropbear 2>/dev/null; sleep 1; start ;;
esac
exit 0
EOF
chmod +x /etc/init.d/S99zdropbear
sync; mount -o remount,ro /
/etc/init.d/S99zdropbear start
```

Если вы хотите протестировать скрипт запуска, можно выполнить даннную команду будучи подключённым через adb на вашей колонке: `/etc/init.d/S99zdropbear start` 
Завершение сеанса adb не убивает ssh-сервер.

При подключении пароля не будет, при запросе пароля нажмите Enter.

```sh
ssh -p 2222 root@АЙПИ.АДРЕС.ЯНДЕКС.СТАНЦИИ
```

Если не пускает — откройте лог-файл при помощи данной команды (через adb shell) `cat /data/opt/etc/dropbear/dropbear.log` и, если надо,
перезапустите сервер этой командой: `/etc/init.d/S99zdropbear restart`.

??? note "Ставили автозапуск по старой версии этой страницы — почините строку запуска"
    Раньше здесь был запуск с `-E` и без `-B`, с ним сервер не стартует: эта сборка
    `dropbear` собрана без syslog, пишет в stderr всегда, и флага `-E` в ней нет.
    Опция `-e` — это другое, передача окружения в сессию, для запуска она не нужна.
    Почините уже установленный скрипт через `adb shell`:

    ```sh
    mount -o remount,rw /
    sed -i 's/ -E 2>>/ 2>>/; s/-p 2222 2>>/-p 2222 -B 2>>/' /etc/init.d/S99zdropbear
    grep -- '-p 2222' /etc/init.d/S99zdropbear      # должно быть: -p 2222 -B 2>>"$LOG"
    sync; mount -o remount,ro /
    /etc/init.d/S99zdropbear stop; /etc/init.d/S99zdropbear start
    ```

!!! danger "Доступ по SSH открыт без пароля для всей локальной сети"
    Dropbear запускается с ключом `-B` (разрешить пустой пароль), иначе вход отклоняется.
    Войти может любой в вашей локальной сети. Не открывайте порты 2222 и 5555 наружу и не
    держите колонку в недоверенной сети.

??? tip "Станция 3 (orion): аппаратно 64-битная, этот dropbear — 32-битный armhf"
    У Orion ядро `aarch64` с включённым `CONFIG_COMPAT=y` — 32-битные бинарники должны
    выполняться через compat-слой, но сам этот `dropbear` на Orion не запускали: вместо
    него собрали и проверили живьём отдельный **64-битный** вариант (взят из пакета Alpine
    `dropbear` для `aarch64`, со своим набором `musl`-библиотек, без зависимости от системных
    `.so` колонки). Автозапуск — тем же `rcS`-механизмом, но дропбир запускается не прямым
    вызовом, а явно через загрузчик (путь к `/lib/ld-musl-aarch64.so.1` в системе не
    существует, поэтому `PT_INTERP` не сработает):

    ```sh
    /data/dropbear-pkg/lib/ld-musl-aarch64.so.1 \
      --library-path /data/dropbear-pkg/lib \
      /data/dropbear-pkg/bin/dropbear -r /data/dropbear-pkg/etc/hk_ed25519 -p 2222 -s
    ```

    Ключ `-s` вместо `-B` — вход только по ключу (без пустого пароля), `authorized_keys`
    лежит не в `/root/.ssh` (там `ro`), а в `/data/dropbear-pkg/.ssh/authorized_keys`; чтобы
    dropbear нашёл его как домашний каталог `root`, `/etc/passwd` подменяется bind-mount'ом
    на свою копию с другим `HOME`:

    ```sh
    mount --bind /data/dropbear-pkg/etc/passwd /etc/passwd
    ```

    Проверено живым тестом с перезагрузкой на двух колонках (заводская `factory-13` и
    retail `0.372.1.21`) — автозапуск и вход по ключу подтверждены оба раза. 32-битный
    `dropbear` из этой страницы на Orion не проверяли, теоретически должен работать через
    `CONFIG_COMPAT`.

## 4. Верните DNS

Теперь можно убрать настройки DNS `179.254.167.126` с роутера, подробнее в
[шаге 7](root.md#restore-dns).

Дальше: **[шаг 3 — пакеты `yse`](packages.md)**.

## Как это устроено

- Корневая ФС `/` смонтирована только для чтения — на Лайте ubifs, на
  [Миди](../devices/station-midi.md#partitions) и [Станции 3](../devices/station-3.md#remount-rw)
  ext4. dm-verity на ней не включён: после `mount -o remount,rw /` правки сохраняются и
  переживают перезагрузку (на Миди проверено на factory-6, на Станции 3 — живым тестом на
  двух прошивках).
- `/data` на Лайте — ссылка на `/bkupgrade/data` (отдельный раздел, ~87 МБ), на Миди и
  Станции 3 — свой раздел eMMC (2.5 ГБ на Миди, ~2.7 ГБ на Станции 3). Свой софт кладите в
  `/data/opt`.
- Скрипты `/etc/init.d/S??*` выполняет `rcS` по алфавиту при загрузке — так работают
  `S99zdropbear` и другие автозапуски из этой вики.
- Сброс к заводским настройкам кнопками очищает `/data` — после него шаги 1–3 придётся повторить.

### Вход по ключу вместо пустого пароля

Чтобы закрыть доступ от чужих рук: `mount -o remount,rw /`, затем `mkdir -p /root/.ssh` и
впишите свой публичный ключ в `/root/.ssh/authorized_keys` (права 700 на каталог, 600 на
файл). После проверки входа по ключу уберите `-B` из строки запуска dropbear и выполните
`sync; mount -o remount,ro /`. Учтите: без ключа и с выключенным `-B` колонка по SSH станет
недоступной (останется ADB). Проверено на живой Мини 2: authorized_keys подхватывается,
`-B` управляет пустым паролем.
