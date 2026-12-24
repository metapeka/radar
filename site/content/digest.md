# Сводка: 30 ноября — 24 декабря 2026

> Что изменилось в безопасности мессенджеров, платформ и практики за четыре недели — и какие действия из-за этого поменялись.

::: {.callout .note}
**Как читать.** В сводку попадает только то, что меняет рекомендации на сайте: новая уязвимость, исправление, изменение практики. Дата среза — 24 декабря 2026. Статусы: **исправлено**, **не подтверждено**, **наблюдение**, **не найдено**.
:::

## Обновить сейчас

| Платформа | Версия | Зачем | Страница |
|---|---|---|---|
| iPhone и iPad | 27.3.1 · iPadOS 26.7.5 · 18.7.13 · iPadOS 17.7.12 | CVE-2026-145459 в MobileBackup эксплуатировалась в целевой атаке; закрывает её только 27.3.1; CISA KEV с 22.12, срок 25.12 | [iOS](ios.html) |
| macOS | 27.3.1 · 26.7.5 · 15.8.5 · 14.8.10 | CVE-2026-114015 (перехват трафика) и CVE-2026-145443; iOS-CVE 145459 в релизы macOS не входит | [macOS](macos.html) |
| Android | патч 2026-12-05 | декабрьский бюллетень от 07.12: 21 CVE, критические в System — CVE-2026-55268, -58820, -59062 | [Android](android.html) |
| Windows 11 | KB5135566 от 08.12 · KB5143579 от 10.12 | плановый Patch Tuesday для 26H2/25H2/24H2; внеплановое — IIS CVE-2026-105519 | [Windows](windows.html) |
| Ubuntu и Debian | glibc по USN-9730-1 / DSA-6693-1 | CVE-2026-136270: локальное повышение привилегий; обновить `libc6` и перезапустить службы | [Linux](linux.html) |
| Firefox | 162.0.1 · ESR 153.9 | MFSA 2026-136, -138, -142: CVE-2026-147090 и CVE-2026-151049 | [Браузеры](browsers.html) |
| Signal | Android 8.14.3+ | CVE-2026-140110, -140111 (18.12) и CVE-2026-144454 (03.12); RingRTC 2.72.0+ закрывает CVE-2026-113380 | [Signal](signal.html) |
| WhatsApp | Android 2.26.35.74+ · iOS 2.26.24.72+ | CVE-2026-23871 в CISA KEV с 09.12 (срок 23.12); новых advisory в декабре нет | [WhatsApp](whatsapp.html) |
| Telegram | последняя версия | заявление об RCE через голосовые (FFmpeg, CVE нет, один источник); виджеты незнакомых ботов не запускать | [Telegram](telegram.html) |
| MAX | — | публичных CVE нет; 213 находок bug bounty не раскрыты — чувствительное не хранить | [MAX](max.html) |
| Роутер | прошивка по advisory вендора | ASUS 3.0.0.6_102, NETGEAR Nighthawk, TP-Link CVE-2026-79062 | [Роутер](routers.html) |
| Администраторам | Exchange, IIS, KEV | Exchange CVE-2026-145693 (CVSS 9.3, эксплуатируется, KEV 07.12); волны KEV 16–23.12 | [Сводка](digest.html) |

## Главное за неделю

| Дата | Что | Кому | Действие |
|---|---|---|---|
| 21.12.2026 | Apple: iOS/iPadOS 27.3.1, iPadOS 26.7.5, 18.7.13, 17.7.12 и macOS 27.3.1 / 26.7.5 / 15.8.5 / 14.8.10; CVE-2026-145459 (MobileBackup) — в целевой атаке, CISA KEV 22.12, срок 25.12 | iPhone/iPad, Mac | iOS 27.3.1 (без 27.3 — 26.7.5, 18.7.13, 17.7.12); 145459 закрыт только в iOS 27.3.1 |
| 18.12.2026 | Signal Android: CVE-2026-140110 и -140111 (GHSL-2026-110/111) — сторонние приложения через MediaSession читают аудиовложения и метаданные переписки | Signal на Android | 8.14.3+ (закрывает и CVE-2026-144454 от 03.12) |
| 09.12.2026 | CISA KEV: WhatsApp CVE-2026-23871 — утечка IP через рекламный ответ Click to WhatsApp, эксплуатация подтверждена, срок 23.12 | администраторам; Android | 2.26.35.74+; ниже — закрыть немедленно |
| 08.12.2026 | Microsoft Patch Tuesday: KB5135566 для Windows 11 26H2/25H2/24H2; Exchange CVE-2026-145693 (XSS в OWA, CVSS 9.3, эксплуатируется, в KEV с 07.12); 10.12 — внеплановое KB5143579 (IIS) | Windows 11; администраторам Exchange и IIS | установить KB5135566; Exchange — декабрьский SU, до него — EM-митигация |
| 08.12.2026 | Mozilla: Firefox 162 и ESR 153.9 (MFSA 136/138); 15.12 — Firefox 162.0.1 (MFSA 142, CVE-2026-151049, high) | всем | Firefox 162.0.1, ESR 153.9 |
| 08.12.2026 | Linux: glibc CVE-2026-136270 (OUTPUT_CHARSET в AT_SECURE, CVSS 7.8); USN-9730-1 для Ubuntu, DSA-6693-1 для Debian | Ubuntu, Debian | `sudo apt full-upgrade`, затем перезапуск служб |
| 07.12.2026 | Android Security Bulletin (обновлён 09.12): патч 2026-12-05, 21 CVE, критические в System — CVE-2026-55268, -58820, -59062; Pixel Update Bulletin 07.12 | Android | обновить систему до уровня 2026-12-05 |
| 07.12.2026 | Telegram: заявление об RCE через голосовые сообщения (ошибка FFmpeg). CVE нет; Telegram говорит про FFmpeg 8.1.2 для мобильных, по Desktop подтверждения нет. Статус **не подтверждено / один источник** | Telegram | последняя версия; голосовые от незнакомых не открывать до обновления |
| 03.12.2026 | Signal Android: CVE-2026-144454 — APNG-декодер до 7.56.5, неконтролируемое выделение памяти | Signal Android | обновление до 8.14.3+ закрывает и это |
| 02–15.12.2026 | Роутеры: ASUS CVE-2026-16688 и -124614 (прошивка 3.0.0.6_102); NETGEAR Nighthawk PHP2SHELL CVE-2026-109618/109619 и CVE-2026-142520; TP-Link CVE-2026-79062 (MediaTek WiFi AP) | владельцам роутеров | сверить модель в advisory и обновить прошивку |
| 07–17.12.2026 | Практика: 1Password — утечка имён и почт, хранилища не затронуты, мастер-пароль не менять, остерегаться фишинга; DoorDash — утечка контактных данных (~274 млн почт в HIBP с 07.12), пароли не затронуты | пользователям 1Password и DoorDash | не вводить пароль по ссылкам из писем; проверить почту в HIBP |

Оговорки к тому, что писали в новостях:

- **Telegram и голосовые** — заявление исследователя и ответ Дурова, а не advisory: CVE не присвоен, независимого подтверждения нет. Обновиться стоит, но называть это «новой CVE Telegram» нельзя.
- **CVE-2026-107181 (Telegram Desktop < 7.2.9)** — ошибка от 07.10.2026, вне окна; 07.12.2026 Ubuntu лишь выпустила USN-9699-1 с исправленным пакетом 7.2.9.
- **CVE-2026-128974 (WhatsApp для iOS)** — присвоен 18.11.2026, вне окна, в advisory WhatsApp не числится; в сводку не включён.
- **MAX** — ZipSlip не подтверждён независимо, новых CVE нет. Слух о TP-Link CVE-2026-98432, а также Narrator и Entra Connect не подтверждены первоисточниками и в сводку не попали.
- **Сроки KEV** — дедлайны 10–23.12.2026 к срезу уже прошли: это значит «закрыть сейчас», а не «успеть к дате».

## Что делать сейчас

### P0

- [ ] iPhone/iPad: 27.3.1; iPadOS 26.7.5, iOS/iPadOS 18.7.13 или iPadOS 17.7.12 — где 27.3 нет. Проверить установку вручную.
- [ ] Mac: 27.3.1 (старшие ветки — 26.7.5, 15.8.5, 14.8.10).
- [ ] Windows 11: KB5135566 (08.12); администраторам — Exchange и IIS (KB5143579).
- [ ] Android: патч-уровень 2026-12-05 (Pixel — Pixel Update Bulletin 07.12).
- [ ] Ubuntu/Debian: обновить glibc (CVE-2026-136270) и перезапустить службы.
- [ ] Firefox: 162.0.1 или ESR 153.9.
- [ ] Signal Android: 8.14.3+; WhatsApp: Android 2.26.35.74+, iOS 2.26.24.72+.
- [ ] Роутер: обновить прошивку по advisory ASUS, NETGEAR или TP-Link, если модель в списке.
- [ ] 1Password: мастер-пароль и Secret Key по письмам не вводить; после утечки DoorDash — проверить почту в HIBP.

### P1

- [ ] Telegram: обновить до последней версии на всех платформах; виджеты незнакомых ботов не запускать.
- [ ] Проверить, что автообновления включены и обновление iOS не отложено.
- [ ] После утечек контактов (1Password, DoorDash) — осторожнее с письмами и звонками, которые знают ваше имя и адрес.
- [ ] MAX: чувствительное не хранить.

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
| 02.12.2026 | ASUS PSIRT | CVE-2026-16688, CVE-2026-124614 | [asus.com](https://www.asus.com/security-advisory/) |
| 03.12.2026 | MITRE, CVE-2026-144454 | APNG-декодер Signal Android | [cve.org](https://www.cve.org/CVERecord?id=CVE-2026-144454) |
| 07.12.2026 | Android Open Source Project | Бюллетень декабря: патч 2026-12-05, 21 CVE | [source.android.com](https://source.android.com/docs/security/bulletin/2026/2026-12-01) |
| 08.12.2026 | Microsoft Support | KB5135566: декабрьское обновление Windows 11 | [support.microsoft.com](https://support.microsoft.com/help/5135566) |
| 08.12.2026 | Microsoft Security Response Center | CVE-2026-145693: XSS в Exchange OWA, CVSS 9.3, эксплуатируется | [msrc.microsoft.com](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-145693) |
| 08.12.2026 | Mozilla | MFSA 2026-136: Firefox 162 | [mozilla.org](https://www.mozilla.org/en-US/security/advisories/mfsa2026-136/) |
| 08.12.2026 | Mozilla | MFSA 2026-138: Firefox ESR 153.9 | [mozilla.org](https://www.mozilla.org/en-US/security/advisories/mfsa2026-138/) |
| 08.12.2026 | Ubuntu Security Notices | USN-9730-1: glibc, CVE-2026-136270 и ещё пять | [ubuntu.com](https://ubuntu.com/security/notices/USN-9730-1) |
| 08.12.2026 | Debian Security | DSA-6693-1: glibc 2.41-12+deb13u6 | [debian.org](https://www.debian.org/security/2026/dsa-6693) |
| 10.12.2026 | Microsoft Support | KB5143579: внеплановое обновление, IIS CVE-2026-105519 | [support.microsoft.com](https://support.microsoft.com/help/5143579) |
| 14.12.2026 | TP-Link | CVE-2026-79062: heap overflow в MediaTek WiFi AP driver | [tp-link.com](https://www.tp-link.com/us/support/faq/5434/) |
| 15.12.2026 | Mozilla | MFSA 2026-142: Firefox 162.0.1, CVE-2026-151049 | [mozilla.org](https://www.mozilla.org/en-US/security/advisories/mfsa2026-142/) |
| 15.12.2026 | NETGEAR Support | Декабрьский advisory: PHP2SHELL в Nighthawk, CVE-2026-142520 | [kb.netgear.com](https://kb.netgear.com/000071028/December-2026-NETGEAR-Security-Advisory) |
| 17.12.2026 | 1Password | Root cause инцидента ноября 2026: утечка имён и почт, хранилища не затронуты | [1password.com](https://1password.com/blog/security-incident-root-cause-remediation-nov-2026) |
| 18.12.2026 | GitHub Security Lab | GHSL-2026-110: аудиовложения Signal Android через MediaSession | [securitylab.github.com](https://securitylab.github.com/advisories/GHSL-2026-110_Signal-Android/) |
| 18.12.2026 | GitHub Security Lab | GHSL-2026-111: метаданные переписки Signal Android | [securitylab.github.com](https://securitylab.github.com/advisories/GHSL-2026-111_Signal-Android/) |
| 21.12.2026 | Apple | iOS/iPadOS 27.3.1: CVE-2026-145459, -114015, -145443 | [support.apple.com](https://support.apple.com/en-us/150281) |
| 21.12.2026 | Apple | macOS Golden Gate 27.3.1: CVE-2026-114015, -145443 | [support.apple.com](https://support.apple.com/en-us/150285) |
| 24.12.2026 | CISA | KEV: CVE-2026-145693 (07.12), CVE-2026-23871 (09.12), CVE-2026-145459 (22.12) | [cisa.gov](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) |
| 24.12.2026 | WhatsApp | Security Advisories: последний блок — ноябрь 2026, декабрьских нет | [whatsapp.com](https://www.whatsapp.com/security/advisories/) |
| 30.11.2026 | DoorDash Help Center | Ноябрьский инцидент: контактные данные, не пароли | [help.doordash.com](https://help.doordash.com/en-us/consumers/article/november-2026-security-incident) |

## См. также

- [Сравнение мессенджеров](comparison.html) — кто что отдаёт и какие CVE были.
- [WhatsApp](whatsapp.html), [Telegram](telegram.html), [Signal](signal.html), [MAX](max.html).
- [iOS](ios.html) — версии, Lockdown Mode, ветка 18.7.
- [Проверка утечек](breaches.html) — что делать после утечки контактов.
- [Методика](methodology.html) — уровни уверенности.
