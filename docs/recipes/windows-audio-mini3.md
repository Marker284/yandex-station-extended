# Звук Windows на Станции Мини 3 по Wi‑Fi

Проверено на Станции Мини 3 (Bergamot) с root и Windows 11. Колонка работает как отдельный выход Windows. В микшере можно направить на неё отдельные приложения. Bluetooth и запущенный AudioRelay не нужны.

Схема: VB-CABLE → FFmpeg/DirectShow → Opus 48 кГц, стерео, 192 Кбит/с, кадры 10 мс → RTP/UDP unicast → FFmpeg → ALSA speakers/dmix. Отдельный TCP-канал синхронизирует громкость и mute в обе стороны.

## Что понадобится

- Своя Станция Мини 3 с root и SSH в локальной сети.
- На колонке: Entware Python, ffmpeg, libopus, aplay, amixer и настроенный выход ALSA `speakers` через dmix.
- На Windows 11: подписанный драйвер [VB-CABLE](https://vb-audio.com/Cable/), Python 3.11, pycaw, comtypes, soundcard, numpy и imageio-ffmpeg.
- Стабильная сеть. В проверенной конфигурации колонка подключена к Wi‑Fi 5 ГГц.

!!! warning "Только свои устройства"
    Перед изменением обёртки запуска сохраните её копию и предусмотрите способ восстановления SSH. Не публикуйте ключи, токены, MAC-адреса и серийные номера.

## Подготовка колонки

Проверьте `uname -m`, `cat /etc/os-release`, `aplay -L` и `cat /etc/asound.conf`. На проверенной колонке ядро сообщает `aarch64`, прошивка — Buildroot, а `speakers` использует `dmix_speakers` при 48 кГц. Для установки пакетов служит `/opt/bin/opkg`, а не apt. Установите ffmpeg, libopus, python3-logging, python3-urllib и python3-codecs, если их ещё нет.

Создайте `/data/opt/bin/station_audio.sdp`:

```text
v=0
o=- 0 0 IN IP4 127.0.0.1
s=Station Mini 3 Opus
c=IN IP4 0.0.0.0
t=0 0
m=audio 4020 RTP/AVP 96
a=rtpmap:96 opus/48000/2
a=fmtp:96 sprop-stereo=1;stereo=1
```

Для приёма FFmpeg используются `-protocol_whitelist file,udp,rtp -max_delay 200000 -i /data/opt/bin/station_audio.sdp`, фильтр `aresample=48000:async=1000:min_hard_comp=0.1:first_pts=0` и вывод `-ac 2 -ar 48000 -f s16le pipe:1`. Подайте этот PCM в `aplay -D speakers -f S16_LE -c 2 -r 48000 -t raw -q -B 200000 -F 20000`. Для постоянной работы запустите процессы под супервизором, который перезапускает их после сбоя. Используйте `speakers`, а не прямой `hw:0,0`, чтобы не конфликтовать с Алисой.

## Настройка Windows

Установите VB-CABLE и выберите его `CABLE Input` в списке устройств вывода. Парное устройство записи `CABLE Output` будет источником FFmpeg. Его альтернативное имя покажет `ffmpeg -list_devices true -f dshow -i dummy`. В проверенной установке выход был переименован в «Яндекс Станция Мини 3», но идентификатор устройства на других ПК будет отличаться.

Отправитель запускает FFmpeg с параметрами `-f dshow -audio_buffer_size 40 -sample_rate 48000 -channels 2 -rtbufsize 2M -i audio=ВАШ_CABLE_OUTPUT`, затем `-af asetpts=N/SR/TB -ac 2 -ar 48000 -c:a libopus -b:a 192k -application lowdelay -frame_duration 10 -payload_type 96 -flush_packets 1 -f rtp rtp://IP_КОЛОНКИ:4020?pkt_size=1200`. В прототипе Python запускает FFmpeg списком аргументов; это избавляет от ошибок экранирования имён устройств. FFmpeg на Windows берётся из imageio-ffmpeg.

## Громкость и проверка

На колонке отдельный сервис принимает по TCP 4011 JSON-команды `{"op":"state"}` и `{"op":"set","volume":20}` с переводом строки. Он обращается к локальному Luna API, а при его недоступности — к amixer. Клиент Windows читает громкость именно виртуального выхода. Громкость Станции общая также для Алисы. Luna округляет до шага 5%; при обратной синхронизации нужно учитывать фактически подтверждённое значение, иначе ползунок будет скакать.

Проверьте знакомый трек, изменение громкости с обеих сторон и mute. Для диагностики отслеживайте журналы FFmpeg/aplay, свежие декодированные кадры и underrun. После перехода с Python PCM/TCP на Opus/RTP пользователь сообщил об отсутствии хрипов и заметной задержки. Общую задержку в миллисекундах не измеряли. Период штатного dmix равен 960 кадрам при 48 кГц, то есть 20 мс; уменьшать все буферы до 10 мс без измерений не стоит.