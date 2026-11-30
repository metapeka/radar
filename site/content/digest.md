# Сводка: 24–30 ноября 2026

> Что изменилось в безопасности мессенджеров и iPhone за неделю — и какие действия из-за этого поменялись.

::: {.callout .note}
**Как читать.** В сводку попадает только то, что меняет рекомендации на сайте: новая уязвимость, исправление, изменение практики. Дата среза — 30 ноября 2026. Статусы: **исправлено**, **не подтверждено**, **наблюдение**, **не найдено**.
:::

## Обновить сейчас

| Платформа | Версия | Зачем | Страница |
|---|---|---|---|
| Telegram | последняя версия | рассылка про уязвимую iOS; виджеты незнакомых ботов не запускать | [Telegram](telegram.html) |
| WhatsApp | Android 2.26.35.74+ · iOS 2.26.24.72+ | три CVE от 20.11: утечка IP, SQL-инъекция, проверка сертификата | [WhatsApp](whatsapp.html) |
| Signal | RingRTC 2.72.0+ | CVE-2026-113380 закрыт, новых advisory нет | [Signal](signal.html) |
| MAX | — | публичных CVE нет; 213 находок bug bounty не раскрыты — чувствительное не хранить | [MAX](max.html) |
| iPhone и iPad | 27.2.1 · 26.7.3 · 18.7.12 | iOS 27.2.1: 9 CVE — App Intents, iMessage, Bluetooth и AirPlay | [iOS](ios.html) |
| Windows 11 | 26H2 · KB5132057 | обновление безопасности от 19.11.2026; ветка 24H2 для домашних версий больше не обновляется | [Windows](windows.html) |
| Windows 10 | только ESU | поддержка закончилась 14.10.2025; патчи — по подписке Extended Security Updates | [Windows](windows.html) |
| macOS | 27.2.1 | обновление от 09.11.2026: 9 CVE, App Intents и iMessage | [macOS](macos.html) |
| Ubuntu и Debian | 26.04.1 LTS · 13.8 | проверить apt list --upgradable и unattended-upgrades | [Linux](linux.html) |
| Android | патч 2026-11-05 | ноябрьский бюллетень: критические RCE в Framework и System | [Android](android.html) |
| Администраторам | патч по KEV | Drupal Core, Mitel MiCollab, Juniper Session Smart, GeoServer, Xen Orchestra | [Сводка](digest.html) |

## Главное за неделю

| Дата | Что | Кому | Действие |
|---|---|---|---|
| 28.11.2026 | Telegram разослал владельцам iPhone с устаревшей iOS предупреждение обновиться. Дуров: «взламывают в массовом масштабе», для взлома может хватить открытия сайта. CVE, затронутых версий и описания атаки нет — статус **не подтверждено** | iPhone и iPad | обновиться до последней доступной версии; ссылки из таких сообщений не открывать |
| 09.11.2026 | iOS 27.2.1: 9 CVE — App Intents (CVE-2026-113963, доступ к данным), iMessage (CVE-2026-113961, -113960), Bluetooth и AirPlay (CVE-2026-113964…-113970), brotli (CVE-2026-111497). Эксплуатацию Apple не заявляла | iPhone 11 и новее, iPad | 27.2.1; ветка 26 — 26.7.3; iPhone XS, XR и старые iPad — 18.7.12 |
| 24–27.11.2026 | CISA KEV: Drupal Core — захват сайта через installer (CVE-2026-132165, -136716); Mitel MiCollab — 5 CVE; Juniper Session Smart — внедрение команд (CVE-2026-103406); GeoServer — 2 CVE; Xen Orchestra — обход аутентификации (CVE-2026-133469). Эксплуатация подтверждена | администраторам | закрыть немедленно: дедлайны 26.11–09.12, большинство уже прошли |
| — | Новых CVE по WhatsApp, Telegram и Signal нет. Два CVE из NVD — сторонние проекты: WordPress-плагин WP Telegram Widget и утилита AutoCua. Статус **не найдено** | всем | действий не требуется |

Три оговорки к тому, что писали в новостях:

- **Рассылка Telegram** — это заявление мессенджера, а не advisory: нет ни CVE, ни затронутых версий, ни описания атаки. SecurityLab пишет, что связи с ноябрьскими CVE Apple никто публично не подтвердил, а независимого подтверждения самой рассылки на момент публикации не было. Обновиться стоит, но переход по ссылкам из таких сообщений — лишний риск: официальные уведомления Telegram приходят из верифицированных аккаунтов и никогда не просят коды.
- **Дедлайны KEV** — часть сроков уже прошла (N-able MailAssure — 26.11, Juniper и Mitel — 28.11). Это значит «закрыть сейчас», а не «успеть к дате».
- **WhatsApp** — страницу advisories с этой сети открыть не удалось (transport error). Поэтому «новых CVE нет» по WhatsApp — это «не найдено», а не «подтверждено отсутствие».

## Что делать сейчас

### P0

- [ ] iPhone/iPad: последняя доступная версия — 27.2.1; для ветки 26 — 26.7.3; для iPhone XS, XR и старых iPad — 18.7.12.
- [ ] Telegram: последняя версия; ссылки из сообщений «обновите iOS» не открывать.
- [ ] WhatsApp: Android 2.26.35.74+, iOS 2.26.24.72+ — если ещё не обновились после 20.11.
- [ ] Signal: RingRTC 2.72.0+ (обновление приложения).
- [ ] Администраторам: закрыть Drupal Core, Mitel MiCollab, Juniper Session Smart, GeoServer и Xen Orchestra — эксплуатация в KEV подтверждена.
- [ ] MAX: новых подтверждённых CVE нет, но 213 находок bug bounty не раскрыты — чувствительное там не хранить.

### P1

- [ ] Проверить, что автообновления включены и обновление iOS не отложено.
- [ ] Пересоздать старые HTML-экспорты Telegram, сделанные до 7.0.1.
- [ ] Для источников и чувствительного — Signal, не MAX и не Telegram-облако.

## Как обновляется сводка

Черновик собирается workflow `.github/workflows/digest.yml` по понедельникам: CISA KEV и NVD. Ниже — что проверить руками. Полный регламент — `EDITORIAL.md` в репозитории.

1. **CISA KEV** — JSON с сайта CISA: какие уязвимости добавили за неделю, есть ли дедлайн.
2. **CVE.org / MITRE** — новые записи по WhatsApp, Telegram, Signal, Apple, Google.
3. **Advisories вендоров** — WhatsApp Security Advisories, Signal Security, Telegram changelog, Apple Security Releases, Android Security Bulletin.
4. **Профильные источники** — The Hacker News, SecurityLab, Xakep, «Коммерсантъ»; только как наводка, не как доказательство.
5. **Проверка** — есть ли CVE, затронутые версии, статус исправления, следы эксплуатации.
6. **Запись** — добавить строку в таблицу, обновить дату среза, при изменении рекомендации поправить страницу мессенджера или платформы.
7. **Провенанс** — снять снапшот источника по правилам `provenance/README.md`.

Правила: не публиковать слух без статуса «не подтверждено»; не смешивать CVE и заявления исследователей; не переносить в сводку всё подряд — только то, что меняет действие читателя.

## Источники

| Дата | Работа | Что даёт | Ссылка |
|---|---|---|---|
| 14.10.2025 | Microsoft | Windows 10: поддержка завершена, патчи только по ESU | [learn.microsoft.com](https://learn.microsoft.com/en-us/lifecycle/products/windows-10-home-and-pro) |
| 10.04.2026 | iXBT | 213 уязвимостей MAX по bug bounty | [ixbt.com](https://www.ixbt.com/news/2026/04/10/belye-hakery-nashli-213-ujazvimostej-v-messendzhere-max-no-v-centre-bezopasnosti-platformy-zajavili-chto-dannye.html) |
| 27.08.2026 | Canonical | Ubuntu 26.04.1 LTS | [releases.ubuntu.com](https://releases.ubuntu.com/26.04/) |
| 20.10.2026 | MITRE | RingRTC в Signal, CVE-2026-113380 | [cve.org](https://www.cve.org/CVERecord?id=CVE-2026-113380) |
| 02.11.2026 | Google | Android: бюллетень ноября, патч 2026-11-05 | [source.android.com](https://source.android.com/docs/security/bulletin/2026/2026-11-01) |
| 09.11.2026 | Apple | iOS 27.2.1: 9 CVE, включая App Intents и iMessage | [support.apple.com](https://support.apple.com/en-us/149715) |
| 19.11.2026 | Microsoft | Windows 11 26H2: KB5132057 | [learn.microsoft.com](https://learn.microsoft.com/en-us/windows/release-health/windows11-release-information) |
| 20.11.2026 | The Hacker News | Три CVE WhatsApp | [thehackernews.com](https://thehackernews.com/2026/11/whatsapp-patches-3-security-flaws.html) |
| 21.11.2026 | Debian | Debian 13.8 (trixie) | [debian.org](https://www.debian.org/releases/) |
| 27.11.2026 | CISA | Новые KEV: Drupal, GeoServer, Mitel, Juniper, Xen Orchestra | [cisa.gov](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) |
| 27.11.2026 | SecurityLab | Рассылка Telegram и оговорка о неподтверждённости | [securitylab.ru](https://www.securitylab.ru/news/584823.php) |
| 28.11.2026 | РБК | Заявление Дурова о массовых взломах iPhone | [rbc.ru](https://www.rbc.ru/technology_and_media/28/11/2026/6b0a19cf9cc234c71f8a31b8) |
| 30.11.2026 | Signal | Благодарности за ноябрь, новых advisory нет | [signal.org](https://signal.org/security) |

## См. также

- [Сравнение мессенджеров](comparison.html) — кто что отдаёт и какие CVE были.
- [WhatsApp](whatsapp.html), [Telegram](telegram.html), [Signal](signal.html), [MAX](max.html).
- [iOS](ios.html) — версии, Lockdown Mode, ветка 18.7.
- [Методика](methodology.html) — уровни уверенности.
