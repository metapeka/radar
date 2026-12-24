# Браузеры

> Браузер — окно во все аккаунты: сохранённые пароли, открытые сессии и расширения переживают перезагрузку и переезд на другое устройство.

::: {.callout .note}
Обновления и ревизия расширений важнее «секретных» настроек: большинство атак приходит через устаревший движок и лишние права.
:::

## Firefox

Обновления декабря 2026:

| Дата | Версия | MFSA | Что важно |
|---|---|---|---|
| 08.12.2026 | Firefox 162 · ESR 153.9 | MFSA 2026-136, MFSA 2026-138 | пакет исправлений; CVE-2026-147090 — повышение привилегий в New Tab Page (moderate) |
| 15.12.2026 | Firefox 162.0.1 | MFSA 2026-142 | CVE-2026-151049 (high): недействительный указатель в Layout: Generated Content, Lists, and Counters |

Актуальная версия на 24.12.2026 — **162.0.1**, для ESR — **153.9**. Следов эксплуатации вживую в advisory нет. Проверка: `Справка → О Firefox`; отложенное фоновое обновление — самый частый случай. Статус — **подтверждено** (Mozilla Security Advisories).

[Чек-лист на сайте](https://metapeka.github.io/radar/browsers.html#firefox) <!--services:firefox-->

## Источники

| Что | Первоисточник |
|---|---|
| Обновление Firefox | [Update Firefox to the latest version](https://support.mozilla.org/en-US/kb/update-firefox-latest-version) |
| Удаление расширений | [Disable or remove Add-ons](https://support.mozilla.org/en-US/kb/disable-or-remove-add-ons) |
| Основной пароль | [Use a Primary Password](https://support.mozilla.org/en-US/kb/use-primary-password-protect-stored-logins) |
| Профили | [Profile Manager](https://support.mozilla.org/en-US/kb/profile-manager-create-remove-switch-firefox-profiles) |

## См. также

- [Менеджеры паролей](passwords.html) — если хранить пароли в браузере не хочется.
- [Сеть и периметр](network.html) — что видно провайдеру и что даёт VPN.
