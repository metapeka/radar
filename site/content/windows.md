# Windows

> На Windows чаще всего угоняют не «вирусом», а стилером, который забирает профиль браузера вместе с сессией WhatsApp Web.

## Где что искать

| Задача | Что смотреть | Раздел |
|---|---|---|
| Зашифровать диск и защитить вход | BitLocker, Secure Boot + TPM 2.0, Windows Hello, UAC | [Механизмы](#механизмы) |
| Остановить стилер и шифровальщик | Defender + ASR, Controlled Folder Access, Smart App Control, Recall выключить | [Механизмы](#механизмы) |
| Понять, что запускается при старте | Run, Startup-папки, Планировщик, службы, WMI-подписки, IFEO, Winlogon | [Автозагрузка](#автозагрузка-и-постоянные-механизмы) |
| Проверить подозрительный процесс или файл | Autoruns, Process Explorer, TCPView, Procmon, проверка подписи | [Инструменты](#инструменты) |
| Найти данные мессенджеров | Signal, Telegram Desktop, WhatsApp Desktop | [Мессенджеры](#мессенджеры-на-windows) |
| Пройти по пунктам P0 / P1 / P2 | Чек-лист под эту страницу | [Чек-лист](#чек-лист) |

Порядок такой: сначала шифрование и вход, потом защита от программ, потом автозапуск и разбор подозрений. Чек-лист внизу — короткая версия того же маршрута.

## Механизмы

| Механизм | Где включить | Что даёт | Приоритет |
|---|---|---|---|
| BitLocker / Device Encryption | Settings → Privacy & security → Device encryption | Шифрование диска | P0 |
| Secure Boot + TPM 2.0 | UEFI, `msinfo32` | Цепочка доверия от прошивки | P0 |
| Windows Hello | Settings → Accounts → Sign-in options | Ключи в TPM, устойчивость к фишингу | P0 |
| UAC | Control Panel → User Accounts | Подтверждение повышения прав | P0 |
| Defender + ASR | Windows Security → Virus & threat protection | Поведенческие правила против LSASS-кражи, WMI-персистентности | P0 |
| Controlled Folder Access | Virus & threat protection → Ransomware protection | Защита документов от шифрования | P0 |
| Credential Guard | Windows Security → Device security | Изоляция хэшей и тикетов | P1 |
| Smart App Control | App & browser control | Блокировка неподписанных и безрепутационных файлов | P1 |
| Administrator Protection | Windows Security → Account protection (26H2) | Повышение прав через Hello, а не «вечный админ» | P1 |
| Recall | Privacy & security → Recall | **Выключить** на общих машинах | P1 |

## Обновления декабря 2026

| Дата | Обновление | Что важно | Кому |
|---|---|---|---|
| 08.12.2026 | KB5135566 (сборки 26300.10248, 26200.10248, 26100.10248) | декабрьский Patch Tuesday для Windows 11 26H2, 25H2 и 24H2 | Windows 11 |
| 10.12.2026 | KB5143579 (внеплановое) | IIS CVE-2026-105519; отдельно .NET CVE-2026-142748 | администраторам IIS и .NET |
| 06–08.12.2026 | Exchange Server: CVE-2026-145693, CVSS 9.3 | XSS в Outlook on the web: письмо от неаутентифицированного отправителя выполняет скрипт в сессии и читает или отправляет почту от имени пользователя; Microsoft: эксплуатируется; CISA KEV с 07.12.2026 (срок 10.12.2026) | администраторам Exchange |

Если Exchange Server стоит на своих серверах: применить декабрьское обновление безопасности. Временная мера до патча — Exchange Emergency Mitigation (EOMT с кодом CVE-2026-42897); она не заменяет обновление, а установка Exchange SE CU1 без декабрьского SU от этой ошибки не защищает. Windows 10 — только по подписке Extended Security Updates (см. [Сводку](digest.html)). Статус — **подтверждено** (MSRC, CISA KEV).

## Автозагрузка и постоянные механизмы

| Место | Как проверить |
|---|---|
| Run / RunOnce | `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`, `HKLM\...\Run` |
| Startup-папки | `%APPDATA%\...\Startup`, `%ProgramData%\...\Startup` |
| Планировщик | `taskschd.msc`, `schtasks /query /v /fo LIST` |
| Службы | `services.msc`, `Get-Service` |
| WMI-подписки | `Get-WmiObject -Namespace root\subscription -Class __EventFilter` |
| IFEO | `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options` |
| AppInit_DLLs | `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows` |
| Winlogon | `...\Winlogon` → `Userinit`, `Shell` |
| Расширения браузера | `edge://extensions`, `chrome://extensions`, `about:addons` — во **всех** профилях |

Практика: один проход Autoruns с включённой проверкой подписей закрывает 90% вопросов «что тут запускается».

## Инструменты

| Инструмент | Что делает |
|---|---|
| Autoruns | Единый список всех точек автозапуска с проверкой подписи |
| Process Explorer | Процессы, handles, подписи, родительские связи |
| TCPView | Активные соединения |
| Process Monitor | Файлы и реестр в реальном времени |
| Defender Offline | Сканирование вне загруженной ОС |
| KVRT | Вторичный сканер для новых образцов |
| `Get-AuthenticodeSignature`, `sigcheck` | Проверка подписи файла |

## Мессенджеры на Windows

| Приложение | Где данные | Чем защищать |
|---|---|---|
| Signal Desktop | `%APPDATA%\Signal` | BitLocker; ключ через DPAPI |
| Telegram Desktop | `%APPDATA%\Telegram Desktop\tdata` | Локальный код-пароль + BitLocker |
| WhatsApp Desktop | `%LOCALAPPDATA%\Packages\...WhatsAppDesktop...\LocalState` | BitLocker; отдельного пароля нет |

Ключевой момент: шифрование диска защищает только выключенный компьютер. Пока вы вошли в систему, стилер читает всё, что читаете вы, — включая расшифрованную базу Signal и `tdata`.

## Чек-лист

[Чек-лист на сайте](https://metapeka.github.io/radar/windows.html) <!--services:windows-->

## Пределы

- Загрузочный имплант и подмена прошивки не видны из ОС; косвенные признаки — Measured Boot и значения PCR в TPM.
- Стилер, отработавший под пользователем, не оставляет надёжных следов.
- «Антивирус молчит» ничего не значит: стилеры обходят сигнатуры и живут в пользовательском профиле.
- Хранить пароли в браузере на общей машине — то же, что оставить их на стикере.

::: {.profile .elevated}
### Что добавить при повышенном профиле

- **Отдельная учётная запись администратора**, повседневная — без прав.
- **ASR-правила в режиме Block**, а не Audit.
- **Sysmon** для истории событий: встроен в 26H2, по умолчанию выключен.
- **Отключить синхронизацию браузера** и вход в него по рабочему профилю.
:::
