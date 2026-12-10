# Музыка без цензуры (FckCensor)

Плагин [FckCensor](https://github.com/Diramix/FckCensor-YAM) перехватывает воспроизведение треков
Яндекс Музыки и подменяет зацензуренные версии на оригиналы без вырезанных слов.

| Способ | Для каких моделей | Проверено на |
|---|---|---|
| [Через YAM](#yam) | 64-битные Станции (`aarch64`) | Станция Мини 2, `0.378.1.19.4915899670.20261204.308`, декабрь 2026 |
| [Напрямую на ARMv7](#jbl) | JBL Link Portable (`armv7l`) | JBL Link Portable, `1.80.0.228.3676569159.20251219.`, декабрь 2026 |

## Через YAM { #yam }

### Требования для YAM { #yam-requirements }

- Колонка с root-доступом и установленным [YAM](packagemanagers.md).
- Архив плагина со страницы [релизов FckCensor-YAM](https://github.com/Diramix/FckCensor-YAM/releases).

### Установка через YAM { #yam-install }

1. Откройте веб-панель YAM в браузере на порту 8099.
2. Перейдите в настройки и включите параметр `allow_plugin_binaries`. Без него менеджер вернёт
   ошибку 400 при установке плагина с бинарными файлами.
3. Откройте вкладку установки плагинов, загрузите архив `.yap` и дождитесь запуска службы.

### Проверка на YAM { #yam-verify }

Запустите голосом трек из базы замен и проверьте лог хука по SSH:

```sh
tail -f /tmp/fckcensor/hook.log
```

При срабатывании в логе появится строка вида `replaced track <ID>`.

### Откат в YAM { #yam-rollback }

Удалите плагин FckCensor в веб-панели YAM и перезагрузите колонку.

## На JBL Link Portable { #jbl }

Готовый архив YAM для этой модели не подходит: система 32-битная, корень защищён от записи,
а менеджера пакетов нет. Бинарник и хук собираются отдельно с патчем под 32-битный ptrace
и особенности штатной библиотеки GStreamer.

### Требования для JBL { #jbl-requirements }

- JBL Link Portable с настроенным [SSH и автозапуском](../start/root-jbl-link-portable.md).
- Около 6 МБ свободного места в разделе данных (или около 2 МБ при сжатии бинарника через UPX).
- На компьютере: Go, Clang с линковщиком lld и Git.

### Сборка для JBL { #jbl-build }

1. Клонируйте исходники плагина:

    ```sh
    git clone https://github.com/Diramix/FckCensor-YAM.git
    cd FckCensor-YAM
    ```

2. В файле `cmd/fckcensor/inject.go` замените функцию `registers`. На 32-битном ARM поле длины
   вектора имеет тип `uint32`, а старому ядру 4.4.22 нужен запасной вызов PTRACE_GETREGS
   и PTRACE_SETREGS:

    ```go
    func registers(pid int, request uintptr, r *armRegisters) error {
    	iov := syscall.Iovec{Base: (*byte)(unsafe.Pointer(r)), Len: uint32(unsafe.Sizeof(*r))}
    	if err := ptrace(request, pid, 1, uintptr(unsafe.Pointer(&iov))); err != nil {
    		legacy := uintptr(12)
    		if request == 0x4205 {
    			legacy = 13
    		}
    		return ptrace(legacy, pid, 0, uintptr(unsafe.Pointer(r)))
    	}
    	if iov.Len != 72 {
    		return fmt.Errorf("expected ARM32 registers, received %d bytes", iov.Len)
    	}
    	return nil
    }
    ```

3. В файле `native/hook.c` внесите три правки для прошивки 2025 года:
    - Удалите объявление и вызов `g_error_free` в функции перехвата и передавайте ноль
      четвёртым аргументом в `parse_full(replacement, 0, 0, 0)`.
    - В функции разбора идентификатора трека ищите расширение после точки, потому что на JBL
      ссылка заканчивается на `/2.mp3`, а не на `/mp3`:

        ```c
        const char *ext = format;
        while (ext < end && *ext != '.') ext++;
        if (ext < end && *ext == '.') ext++;
        else ext = format;
        if (format <= url || (strncmp(ext, "aac", 3) && strncmp(ext, "mp3", 3) && strncmp(ext, "opus", 4) && strncmp(ext, "flac", 4))) return 0;
        ```

    - В конструкторе добавьте поиск скрытого `gst_parse_launch` по смещению от экспортируемого
      метода инициализации пайплайна. В прошивке `1.80.0.228.3676569159.20251219.` адреса
      в библиотеке `libquasar_gstreamer.so` равны `0x3eaf18` и `0x1e5dc4`:

        ```c
        if (!symbol) {
            void *init_pipe = dlsym(library_handle, "_ZN6quasar9gstreamer20GstreamerAudioPlayer12initPipelineERKNSt4__y112basic_stringIcNS2_11char_traitsIcEENS2_9allocatorIcEEEE");
            if (init_pipe) {
                symbol = (void *)((((uintptr_t)init_pipe & ~1U) - 0x1e5dc4U + 0x3eaf18U) | 1U);
            }
        }
        ```

4. Соберите бинарник и библиотеку хука под 32-битный ARM:

    === "Linux и macOS"

        ```sh
        CGO_ENABLED=0 GOOS=linux GOARCH=arm GOARM=7 \
          go build -trimpath -gcflags=all=-l -ldflags="-s -w -buildid=" \
          -o fckcensor ./cmd/fckcensor

        clang --target=armv7-linux-gnueabihf -mthumb -Os -fPIC \
          -ffunction-sections -fdata-sections -shared -nostdlib \
          -fuse-ld=lld -fomit-frame-pointer \
          -Wl,--gc-sections,-s,-soname,libfckcensor.so \
          -o libfckcensor.so native/hook.c
        ```

    === "Windows (PowerShell)"

        ```powershell
        $env:CGO_ENABLED = "0"
        $env:GOOS = "linux"
        $env:GOARCH = "arm"
        $env:GOARM = "7"
        go build -trimpath -gcflags=all=-l -ldflags="-s -w -buildid=" -o fckcensor ./cmd/fckcensor

        clang --target=armv7-linux-gnueabihf -mthumb -Os -fPIC `
          -ffunction-sections -fdata-sections -shared -nostdlib `
          -fuse-ld=lld -fomit-frame-pointer `
          -Wl,--gc-sections,-s,-soname,libfckcensor.so `
          -o libfckcensor.so native/hook.c
        ```

### Установка на JBL { #jbl-install }

1. Создайте на колонке каталоги `/data/fckcensor/bin` и `/data/fckcensor/lib` и скопируйте
   туда собранные бинарник и библиотеку.
2. Создайте скрипт запуска `/data/fckcensor/service.sh`:

    ```sh
    #!/bin/sh
    set -eu
    DIR=/data/fckcensor
    PIDFILE=/run/fckcensor.pid
    LOG=/tmp/fckcensor/service.log
    mkdir -p /tmp/fckcensor
    if [ -f /system/vendor/quasar/ca-certificates.crt ]; then
      export SSL_CERT_FILE=/system/vendor/quasar/ca-certificates.crt
    fi
    start() {
      if [ -s "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
        return 0
      fi
      nohup "$DIR/bin/fckcensor" -library "$DIR/lib/libfckcensor.so" >> "$LOG" 2>&1 < /dev/null &
      echo "$!" > "$PIDFILE"
    }
    stop() {
      if [ -s "$PIDFILE" ]; then
        kill "$(cat "$PIDFILE")" 2>/dev/null || true
        rm -f "$PIDFILE"
      fi
      killall fckcensor 2>/dev/null || true
    }
    case "${1:-start}" in
      start) start ;;
      stop) stop ;;
      restart) stop; sleep 1; start ;;
    esac
    ```

3. Выдайте права на выполнение, добавьте хук автозапуска и защитите файлы от сброса:

    ```sh
    chmod 755 /data/fckcensor/bin/fckcensor /data/fckcensor/service.sh
    chmod 644 /data/fckcensor/lib/libfckcensor.so
    chattr -i /data/jbl-autostart/hooks.d
    cat << 'EOF' > /data/jbl-autostart/hooks.d/20-fckcensor.sh
    #!/bin/sh
    exec /data/fckcensor/service.sh start
    EOF
    chmod 700 /data/jbl-autostart/hooks.d/20-fckcensor.sh
    chattr -R +i /data/fckcensor
    chattr +i /data/jbl-autostart/hooks.d/20-fckcensor.sh
    chattr +i /data/jbl-autostart/hooks.d
    ```

4. Запустите службу:

    ```sh
    /data/fckcensor/service.sh start
    ```

### Проверка на JBL { #jbl-verify }

Откройте оба лога по SSH и включите трек с цензурой:

```sh
cat /tmp/fckcensor/service.log
cat /tmp/fckcensor/hook.log
```

В логе службы отобразится число загруженных треков и успешный инжект, а в логе хука появится
строка вида `replaced track <ID>`.

### Откат на JBL { #jbl-rollback }

Остановите службу, снимите защиту с файлов и удалите каталог:

```sh
/data/fckcensor/service.sh stop
chattr -i /data/jbl-autostart/hooks.d
chattr -i /data/jbl-autostart/hooks.d/20-fckcensor.sh
rm -f /data/jbl-autostart/hooks.d/20-fckcensor.sh
chattr +i /data/jbl-autostart/hooks.d
chattr -R -i /data/fckcensor
rm -rf /data/fckcensor
```

После удаления перезагрузите колонку, чтобы выгрузить библиотеку хука из процесса `mediad`.

## Ограничения { #limits }

- Смещения в хуке для JBL Link Portable привязаны к прошивке `1.80.0.228.3676569159.20251219.`;
  на других версиях их нужно пересчитать по библиотеке `libquasar_gstreamer.so`.
- Заменяются только треки из базы проекта FckCensor; для загрузки списка нужен выход в интернет.
- Защита флагом `chattr +i` сохраняет файлы в разделе данных при сбросе кнопкой Mute.

## Как это работает { #how }

Демон скачивает базу соответствий треков, ждёт запуска процесса воспроизведения и через ptrace
подгружает в него библиотеку хука. Библиотека перехватывает вызов `gst_parse_launch` в GStreamer,
извлекает идентификатор трека из ссылки и при наличии оригинала подставляет альтернативный поток
в `gst_parse_launch_full`.
