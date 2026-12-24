# Менеджеры паролей

> Один мастер-пароль вместо десятков повторяющихся. Менеджер закрывает кражи из баз сайтов и подбор пароля, но не спасает от фишинга, заражённого устройства и потери аварийного доступа.

::: {.callout .warning}
Потеря мастер-пароля и аварийного ключа означает потерю хранилища: у облачных менеджеров восстановления нет. Аварийный доступ храните вне менеджера — на бумаге или на отдельном носителе.
:::

## Что защищено, а что нет

| Объект | Защита | Комментарий |
|---|---|---|
| Пароли в хранилище | Шифрование на устройстве | Провайдер видит шифротекст, а не пароли |
| Мастер-пароль | Не хранится у провайдера | 1Password добавляет к нему Secret Key |
| Повторно использованные пароли | Не защищены | Менеджер помогает найти их и заменить |
| Фишинг | Частично | Автозаполнение не сработает на чужом домене, но привычка вводить пароль руками возвращает риск; после утечки контактов письма бывают персонализированными (1Password, DoorDash) |
| Разблокированное устройство | Не защищено | Автоблокировка менеджера и блокировка ОС обязательны |

## Как выбрать

- **Облачный** (Bitwarden, 1Password) — синхронизация и аварийный доступ из коробки. Цена — доверие провайдеру и аккаунт как единая точка отказа.
- **Локальный** (KeePassXC) — файл под вашим контролем, без аккаунта. Синхронизацию и резервные копии делаете сами.

## Bitwarden

[Чек-лист на сайте](https://metapeka.github.io/radar/passwords.html#bitwarden) <!--services:bitwarden-->

## 1Password {#1password}

**Инцидент ноября 2026.** Атакующий получил доступ к части бэкенд-систем 1Password и скопировал данные аккаунтов пользователей 1Password.com (США): имена и адреса почты для входа. Хранилища и ключи не затронуты — 1Password не имеет доступа к паролям и Secret Key; менять мастер-пароль и Secret Key **не нужно**. Риск — целевой фишинг по реальным именам и почтам (письма про приглашения или восстановление аккаунта). Правило: 1Password не просит мастер-пароль, Secret Key или код по почте; входить только через приложение или вручную набранный `1password.com`. Статус — **подтверждено** (блог 1Password, root cause 17.12.2026).

[Чек-лист на сайте](https://metapeka.github.io/radar/passwords.html#1password) <!--services:onepassword-->

## KeePassXC

[Чек-лист на сайте](https://metapeka.github.io/radar/passwords.html#keepassxc) <!--services:keepassxc-->

## Источники

| Что | Первоисточник |
|---|---|
| Bitwarden: двухшаговая аутентификация | [Two-Step Login](https://bitwarden.com/help/setup-two-step-login) |
| Bitwarden: алгоритмы вывода ключа | [Encryption Key Derivation](https://bitwarden.com/help/kdf-algorithms) |
| Bitwarden: автоблокировка | [Automatic Logout or Lock](https://bitwarden.com/help/vault-timeout) |
| 1Password: двухфакторная аутентификация | [Turn on two-factor authentication](https://support.1password.com/two-factor-authentication) |
| 1Password: аварийный набор | [Get to know your Emergency Kit](https://support.1password.com/emergency-kit) |
| 1Password: Secret Key | [Find your Secret Key](https://support.1password.com/secret-key) |
| 1Password: автоблокировка | [Unlock and auto-lock settings](https://support.1password.com/unlock-auto-lock) |
| KeePassXC: руководство | [User Guide](https://keepassxc.org/docs/KeePassXC_UserGuide) |

## См. также

- [Модель угроз](threat-model.html) — от кого защищаемся и какой профиль риска.
- [Реагирование](incident-response.html) — что делать, если аккаунт уже угнали.
- [iOS](ios.html) и [Android](android.html) — блокировка устройства и автозаполнение.
