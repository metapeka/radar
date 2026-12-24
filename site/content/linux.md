# Linux

> На настольном Linux главный вектор — не руткит, а кража сессионных данных из домашнего каталога: `tdata`, профиль Signal, IndexedDB WhatsApp Web.

## Механизмы

| Механизм | Команда / место | Что даёт | Приоритет |
|---|---|---|---|
| LUKS2 | `cryptsetup luksDump /dev/nvme0n1p3` | Шифрование диска | P0 |
| Secure Boot | `mokutil --sb-state`, `bootctl status` | Подпись загрузчика и ядра | P1 |
| Автообновления | `unattended-upgrades` / `dnf-automatic` | Патчи безопасности без ручных действий | P0 |
| Брандмауэр | `ufw`, `nftables`, `firewalld` | Закрытые входящие | P1 |
| Блокировка экрана | `gsettings ... idle-delay`, `loginctl lock-session` | Физическая защита | P0 |
| AppArmor / SELinux | `aa-status` / `getenforce` | MAC-профили приложений | P1 |
| USBGuard | `usbguard list-devices` | Защита от BadUSB | P2 |

## Ubuntu и Debian

Два дистрибутива, которые встречаются чаще остальных. Отличия — в том, что включено по умолчанию; команды общие.

| Задача | Ubuntu | Debian |
|---|---|---|
| Автообновления безопасности | `unattended-upgrades` установлен с 18.04: проверить `systemctl status unattended-upgrades` | по умолчанию не включён: `sudo apt install unattended-upgrades`, затем `sudo dpkg-reconfigure -plow unattended-upgrades` |
| Репозиторий безопасности | включён | проверить строку `security` в `/etc/apt/sources.list` и `/etc/apt/sources.list.d/` |
| Ручная проверка обновлений | `sudo apt update && apt list --upgradable` | то же |
| Установка обновлений | `sudo apt full-upgrade` | то же |
| Перезагрузка после ядра | `test -f /var/run/reboot-required && cat /var/run/reboot-required.pkgs` | то же; `sudo needrestart -r l`, если установлен |
| Брандмауэр | `ufw` установлен, но выключен: `sudo ufw default deny incoming`, `sudo ufw allow ssh`, `sudo ufw enable`, `sudo ufw status verbose` | `sudo apt install ufw`, дальше те же команды |
| AppArmor | включён: `aa-status` | `sudo apt install apparmor apparmor-utils`, затем `aa-status` |
| Snap-пакеты | `snap list`, `snap refresh --list`; обновляются автоматически | не используется по умолчанию |
| Чистка старых ядер | `sudo apt autoremove --purge` | то же |

Что проверить руками:

- **Лог автообновлений.** `/var/log/unattended-upgrades/unattended-upgrades.log` — видно, что реально поставилось, а что осталось в `blacklist`.
- **Отложенные обновления.** `apt-mark showhold` — пакет в hold не обновится никогда, пока его не снимут.
- **Требуется перезагрузка.** После обновления ядра и systemd защита работает только после ребута; `needrestart` показывает, какие службы ещё живут со старыми библиотеками.
- **Сторонние репозитории.** Каждый PPA и сторонний `deb` — доверие его владельцу; `ls /etc/apt/sources.list.d/`.

## Декабрь 2026: glibc CVE-2026-136270

| Параметр | Значение |
|---|---|
| CVE | CVE-2026-136270, CVSS 7.8 |
| Что | glibc неправильно обрабатывает переменную окружения `OUTPUT_CHARSET` в AT_SECURE-программах: локальный пользователь может повысить привилегии |
| Ubuntu | USN-9730-1 (08.12.2026): 26.10 — 2.44-1ubuntu2.2, 26.04 LTS — 2.43-2ubuntu2.8, 24.04 LTS — 2.39-0ubuntu8.13, 22.04 LTS — 2.35-0ubuntu3.19 |
| Debian | DSA-6693-1 (08.12.2026): trixie — 2.41-12+deb13u6 |
| Действие | `sudo apt full-upgrade`; затем `needrestart` или перезагрузка — новые процессы подхватят обновлённую glibc |

В тот же выпуск вошли ещё пять CVE glibc (DoS в regex, scanf, iconv, glob) — все закрываются тем же обновлением. Статус — **подтверждено** (Ubuntu Security, Debian Security).

## Изоляция приложений

| Механизм | Команда | Что даёт |
|---|---|---|
| Flatpak | `flatpak info --show-permissions org.telegram.desktop` | Песочница: нет доступа к `$HOME`, кроме своего каталога |
| Override прав | `flatpak override --user --nofilesystem=home --nosocket=x11 <app>` | Убирает лишние доступы |
| Flatseal | GUI к тем же правилам | Удобная ревизия |
| firejail | `firejail --private firefox` | Профили для нативных сборок |
| Wayland | `echo $XDG_SESSION_TYPE` | На X11 любой клиент читает чужие нажатия и экран |

Практика: мессенджеры и браузер — в Flatpak с урезанными правами; веб-WhatsApp — в отдельном профиле браузера без расширений.

## Аудит и обнаружение

| Механизм | Команда | Что даёт |
|---|---|---|
| journald постоянно | `Storage=persistent` в `journald.conf.d` | Логи переживают перезагрузку |
| auditd | `augenrules --load`, `ausearch -k key` | События доступа и исполнения |
| AIDE | `aide --check` | Целостность файлов относительно базы |
| Проверка пакетов | `dpkg --verify`, `rpm -Va`, `pacman -Qkk` | Подмена файлов пакетов |
| osquery | `osqueryi 'select * from startup_items;'` | SQL-инвентарь |
| bpftrace | `bpftrace -e 'tracepoint:syscalls:sys_enter_execve {...}'` | Живое наблюдение за запуском процессов |

## Автозагрузка и постоянные механизмы

| Место | Команда |
|---|---|
| systemd (system) | `systemctl list-unit-files --state=enabled` |
| systemd (user) | `systemctl --user list-unit-files --state=enabled` |
| XDG autostart | `ls ~/.config/autostart /etc/xdg/autostart` |
| cron / at | `crontab -l`, `ls /etc/cron.*`, `atq`, `systemctl list-timers --all` |
| Shell-хуки | `grep -nE '^[^#]' ~/.bashrc ~/.profile /etc/profile` |
| Преload | `cat /etc/ld.so.preload`, `grep -rn LD_PRELOAD ~ /etc 2>/dev/null` |
| SSH | `cat ~/.ssh/authorized_keys` |
| sudo | `sudo visudo -c`, `ls -la /etc/sudoers.d/` |
| Модули ядра | `lsmod`, `/etc/modprobe.d/` |

## Мессенджеры на Linux

| Приложение | Где данные | Чем защищать |
|---|---|---|
| Telegram Desktop | `~/.local/share/TelegramDesktop/tdata` | Локальный код-пароль + LUKS |
| Signal Desktop | `~/.config/Signal` (ключ в keyring) | LUKS + заблокированный keyring |
| WhatsApp Desktop | `~/.config/<app>` или Flatpak-каталог | LUKS + изоляция профиля |
| WhatsApp Web | `<profile>/Default/IndexedDB/https_web.whatsapp.com_*` | Отдельный профиль браузера |

Права: `chmod 700 ~/.config/Signal ~/.local/share/TelegramDesktop`, `umask 0077`.

## Чек-лист

[Чек-лист на сайте](https://metapeka.github.io/radar/linux.html) <!--services:linux-->

## Источники

| Что | Первоисточник |
|---|---|
| Автообновления Ubuntu | [documentation.ubuntu.com](https://documentation.ubuntu.com/security/security-updates) |
| `unattended-upgrades` | [manpages.debian.org](https://manpages.debian.org/bookworm/unattended-upgrades/unattended-upgrades.8.en.html) |
| `ufw` | [manpages.debian.org](https://manpages.debian.org/bookworm/ufw/ufw.8.en.html) |
| `aa-status` | [manpages.debian.org](https://manpages.debian.org/bookworm/apparmor/aa-status.8.en.html) |

## Пределы

- `rkhunter` и `chkrootkit` знают только старые сигнатуры и проверяют систему штатными утилитами, которые руткит может подменять. «Чисто» от них ничего не доказывает.
- ClamAV полезен для чужих файлов (Windows-образцы, почта), но не для свежего JS-стилера в npm.
- Прошивка, Intel ME и AMD PSP — вне досягаемости из ОС.
- Компрометация уровня root не «лечится»: правильный ответ — переустановка с чистого носителя и ротация всех сессий.
