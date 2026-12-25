# Что может VPN-приложение на телефоне и компьютере

> VPN-приложение получает не «доступ к интернету», а управление всем сетевым трафиком устройства. На Android и iPhone это отдельное системное разрешение, на компьютере — виртуальный сетевой адаптер и маршруты. Поэтому сначала смотрят, кто издатель, какие разрешения просит приложение и что заявляет о данных, и только потом думают о стране сервера.

::: {.callout .note}
**Как читать.** Статусы: **Подтверждено** — два независимых источника или документация вендора; **Один источник** — одна публикация; **Оценка** — наш вывод. Технические детали ниже сверены с документацией Android, Apple и ядра Linux 25.12.2026; примеры утечек — из [инцидентов с VPN-сервисами](vpn-incidents.html).
:::

## Коротко

- **VPN-разрешение = доступ ко всему IP-трафику.** На Android приложение читает исходящие пакеты и возвращает входящие через локальный TUN-интерфейс; маршруты и DNS-сервер задаёт оно само.
- **На iPhone и iPad** VPN настраивает либо стандартный клиент системы (IKEv2, L2TP/IPsec и др.), либо приложение с расширением Network Extension.
- **На компьютере** VPN-клиент создаёт виртуальный сетевой адаптер (в Linux — TUN/TAP) или направляет трафик через системный прокси.
- **Помимо трафика** приложение может располагать аккаунтом и платежом, рекламным ID, моделью устройства и версией ОС, IP и геолокацией, историей подключений; часть этих данных реально утекала в инцидентах.
- **Провайдер VPN видит домены, адреса назначения, время и объём**, но не содержимое HTTPS/QUIC. DNS может уходить к провайдеру, мимо него или третьей стороне.
- **Главный риск на телефоне** — не «страна сервера», а доверие ко всему приложению: его разрешениям, сторонним SDK и просьбам установить сертификат или профиль. Известны случаи, когда VPN-приложения превращали устройство в чужую прокси-точку.

## Что технически получает приложение с VPN-разрешением

| Платформа | Что получает приложение | Где граница | Источник |
|---|---|---|---|
| Android | Служба `VpnService`: читает исходящие IP-пакеты из локального TUN-интерфейса, шифрует и отправляет на шлюз, входящие пишет обратно. Через `VpnService.Builder` задаёт маршруты (`0.0.0.0/0` или `::/0` — весь трафик), DNS-сервер, списки разрешённых и запрещённых приложений, обход VPN (`allowBypass`). | Активное VPN на профиль одно; пользователь подтверждает разрешение в системном диалоге. Список разрешённых приложений сужает туннель до них; `allowBypass` позволяет приложениям уходить мимо VPN. Always-on VPN с Android 7.0 может запускаться при загрузке. | [Android Developers](https://developer.android.com/develop/connectivity/vpn) (`android-vpn-guide`) |
| iPhone и iPad | Собственное VPN-решение работает как расширение Network Extension; базовый класс пакетного туннеля — `NEPacketTunnelProvider`. Стандартные IKEv2, L2TP over IPsec и Cisco IPsec система умеет без сторонних приложений. | VPN On Demand, per-app VPN (только управляемые приложения) и Always On VPN (IKEv2, весь IP-трафик) описаны Apple для управляемых конфигураций. Стороннее приложение получает то, что разрешит система и профиль. | [Apple: VPN overview](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web) (`apple-vpn-overview`), [NEPacketTunnelProvider](https://developer.apple.com/documentation/networkextension/nepackettunnelprovider) (`apple-nepackettunnelprovider`) |
| macOS | Тот же Network Extension (пакетный туннель поддерживается с macOS 10.11); также встроенные протоколы. | Как на iOS: туннель управляется системой и приложением-провайдером. | [NEPacketTunnelProvider](https://developer.apple.com/documentation/networkextension/nepackettunnelprovider), [Apple](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web) |
| Linux и другие настольные ОС | Драйвер TUN/TAP передаёт пакеты между ядром и программой в пространстве пользователя: программа открывает `/dev/net/tun`, создаёт `tun0`/`tap0` и читает/пишет пакеты. Для создания устройства нужны права `CAP_NET_ADMIN`. | Пока файловый дескриптор открыт, интерфейс и маршруты существуют; закрыла программа дескриптор — интерфейс и маршруты исчезают. На Windows и macOS есть собственные виртуальные адаптеры с тем же принципом (оценка). | [Документация ядра Linux](https://docs.kernel.org/networking/tuntap.html) (`kernel-tuntap`) |

**Что это значит на практике.**

- Если приложение просит маршрут по умолчанию, через него идёт весь IP-трафик телефона — включая банк, почту и мессенджеры, — пока включён VPN. Приложение может не пропускать часть адресов, менять DNS и решать, какие приложения в туннель не пускать: это штатные возможности `VpnService.Builder`, а не взлом.
- На Android приложение с VPN-разрешением видит трафик всех приложений, которые не исключены. Системный значок VPN в строке состояния — признак того, что туннель активен; список незнакомых VPN стоит проверять в настройках.
- Документация Android прямо предупреждает разработчика: шифрование между приложением и VPN-шлюзом должно быть стойким. Наличие VPN-разрешения само по себе не гарантирует ни шифрования, ни честного туннеля — это проверяется репутацией, аудитом и поведением клиента.
- На iPhone и iPad приложение с собственным протоколом работает как расширение; его настройки отображаются в «Настройки → Основные → VPN и управление устройством».

## Что приложение может собирать о вас и устройстве

| Категория | Что это может быть | Где посмотреть до установки |
|---|---|---|
| Аккаунт и платёж | Почта, телефон, пароль, платёжные данные; в утечках встречались пароли в открытом виде и частичные данные банковских карт | Политика конфиденциальности, раздел «Безопасность данных» в Google Play |
| Идентификаторы и реклама | Рекламный ID Android, идентификаторы устройства и модели, в утечках — IMSI и серийный номер; версия ОС | Раздел «Безопасность данных», разрешения, правила Android об Advertising ID ([user-data-ids](https://developer.android.com/identity/user-data-ids), `android-user-data-ids`) |
| Сеть и местоположение | IP-адрес, страна и город, оператор связи, сервер подключения, время и длительность сеансов | Политика конфиденциальности, «Безопасность данных» |
| Трафик | Домены и IP-адреса назначения, DNS-запросы, объём, время; содержимое HTTPS/QUIC — нет | См. следующий раздел; для HTTPS — это граница протокола, для HTTP — нет |
| Сторонние SDK | Аналитика, реклама, готовые proxy-библиотеки, унаследовавшие доступ к трафику и разрешениям приложения | Раздел «Безопасность данных» (разработчик обязан заявить сбор и через сторонние SDK), состав приложения, публикации об утечках |

**Статусы.** Обязанность раскрывать сбор и передачу данных, включая сторонние SDK, установлена правилами Google Play — **подтверждено** [Data safety](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en) (`play-data-safety`). Сами перечисленные категории в утечках — **подтверждено** инцидентами: в базе UFO VPN лежали пароли в открытом виде, IP-адреса, время подключений, геометки, характеристики устройства и ОС ([Comparitech](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/), `comparitech-ufo-vpn-2020`); в данных SuperVPN и GeckoVPN — почты, страна входа, даты и время входов, модель устройства, IMSI и серийный номер ([HIBP](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN), `hibp-supervpn-geckovpn`); в утечке SplitVPN 2026 года — IP-адреса, страна и частичные данные карт ([HIBP](https://haveibeenpwned.com/Breach/SplitVPN), `hibp-splitvpn`; [Bitdefender](https://www.bitdefender.com/en-us/blog/hotforsecurity/splitvpn-breach-58-million-connection-logs), `bitdefender-splitvpn-2026`).

Что стоит помнить о рекламном ID: на Android это сбрасываемый пользователем идентификатор для рекламы; правила требуют уважать отказ от персонализации и не связывать новый ID с прежним без согласия. Если приложение просит больше идентификаторов или доступов, чем нужно для VPN, — это повод не устанавливать его ([Android Developers](https://developer.android.com/identity/user-data-ids), `android-user-data-ids`).

## Что видит провайдер VPN и чего не видит

| Видит провайдер VPN | Не видит |
|---|---|
| Ваш IP-адрес, время подключения, объём и длительность сеанса | Пароли и содержимое страниц на HTTPS-сайтах и в QUIC-соединениях — если сертификаты и приложения не перехвачены |
| IP-адреса назначения и обычно домены (через DNS-запросы и имя сайта при установке TLS-соединения, если не используются шифрованный DNS и ECH) | Содержимое переписки в мессенджерах со сквозным шифрованием: оно зашифровано на устройстве |
| DNS-запросы, если устройство отправляет их резолверу провайдера VPN; при использовании стороннего публичного DNS запросы видит он | Посещённые страницы внутри HTTPS-сайта (путь URL) — только домен и объём |
| Список приложений, если туннель пропускает весь трафик, и подключения к конкретным серверам | Ваши реальные ФИО и адрес, пока вы сами не вошли в аккаунт с ними и не указали их при регистрации |

**Статусы и нюансы.** Границы «домен виден, содержимое HTTPS — нет» — **оценка** на основе устройства DNS/TLS; для HTTP-сайтов и приложений без TLS содержимое видно провайдеру, поэтому их не стоит использовать в туннеле для чувствительного. Что VPN-провайдеры действительно не всегда справляются с DNS и изоляцией, показывает исследование 80 настольных VPN (NDSS 2022, VPNInspector/VPNalyzer): 29 провайдеров использовали сторонние публичные DNS-сервисы, у 8 обнаружились DNS-утечки при сбое туннеля, у 5 — утечка IPv6 к оператору ([VPNInspector (VPNalyzer)](https://www.ndss-symposium.org/wp-content/uploads/2022-285-paper.pdf), `vpn-inspector-ndss-2022`, **подтверждено** прямым измерением). А у UFO VPN в открытом доступе лежали журналы подключений и IP-адреса, хотя сервис заявлял об их отсутствии ([Comparitech](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/), [ESET](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/)).

Иными словами, вы меняете наблюдение оператора связи на наблюдение провайдера VPN. Доверие к нему — такая же часть защиты, как шифрование туннеля. Если у провайдера украли приватные ключи, как у NordVPN в 2018 году, появляется риск подделки его собственных серверов и сайта ([ZDNET](https://www.zdnet.com/article/nordvpn-confirms-data-center-breach/), [Ars Technica](https://arstechnica.com/information-technology/2019/10/hackers-steal-secret-crypto-keys-for-nordvpn-heres-what-we-know-so-far/)).

## Чем полезны и чем опасны лишние разрешения, сертификаты и профили

- **VPN-разрешение и без того максимально широкое.** Любые дополнительные разрешения — доступ к уведомлениям, специальным возможностям (Accessibility), администраторы устройства, показ поверх других окон — дают приложению гораздо больше, чем туннель. Как проверить эти пять опасных разрешений на Android, написано в [«Телефон за 15 минут»](fam-phone.html).
- **Сертификат доверия.** Установка корневого сертификата позволяет владельцу соответствующего ключа вскрывать HTTPS-трафик приложений, которые этому сертификату доверяют. VPN-приложению для работы такой сертификат не нужен: если его просят установить «для ускорения» или «для обхода блокировок» — это красный флаг. На iPhone/iPad незнакомый профиль в «Настройки → Основные → VPN и управление устройством» даёт управление VPN-конфигурациями; безопасная настройка идёт через приложение провайдера, которое вы выбрали сами, или через управляемую организацией конфигурацию ([Apple](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web), `apple-vpn-overview`).
- **«Бесплатный VPN с рекламой».** Реклама — часть дохода приложения. В утечке UFO VPN нашлись домены, с которых бесплатным пользователям вставлялась реклама в браузер ([Comparitech](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/), `comparitech-ufo-vpn-2020`, **один источник**). Google Play запрещает приложениям вмешиваться в работу устройства и сети без разрешения и загружать исполняемый код не из магазина ([Device and Network Abuse](https://support.google.com/googleplay/android-developer/answer/16559646?hl=en), `play-device-network-abuse`).
- **Сторонние SDK наследуют доступ приложения.** Если в VPN-приложении есть рекламный или proxy-SDK, он работает с теми же сетевыми правами. Google Play требует раскрывать сбор данных и через сторонние библиотеки, но проверяет это по декларации разработчика ([Data safety](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en), `play-data-safety`).

## Устройство как чужая прокси-точка (proxyware)

Отдельный класс риска — VPN-приложения, которые получают доход, пропуская чужой трафик через ваш телефон или компьютер. Пользователь при этом видит обычный «бесплатный VPN».

- **911 S5 (2024).** По данным ФБР, ботнет охватывал около 19 млн IP-адресов примерно в 190 странах и работал с 2014 по 2022 год. Люди ставили бесплатные приложения MaskVPN, DewVPN, PaladinVPN, ProxyGate, ShieldVPN, ShineVPN и не знали, что их устройства стали прокси-серверами для чужих клиентов. **Подтверждено** — [heise](https://www.heise.de/en/news/Largest-botnet-ever-911-S5-Suspect-arrested-9740951.html) (`heise-911s5-2024`) и [Kaspersky](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`).
- **Proxylib и Asocks (2024).** Human Security нашла в Google Play не менее 28 VPN-приложений с Golang-библиотекой, подключавшей Android-устройство к сети жилых прокси; библиотеку также нашли в SDK LumiApps. Все эти приложения были удалены из магазина. **Один источник** — [SecurityWeek](https://www.securityweek.com/vpn-apps-on-google-play-turn-android-devices-into-proxies/) (`securityweek-proxylib-2024`); отчёт Human Security автоматической проверке недоступен.
- **Маскировка под VPN (2024).** Kaspersky сообщила о росте числа пользователей, встретивших приложения, выдающие себя за бесплатные VPN, в 2,5 раза в третьем квартале 2024 года по сравнению со вторым. **Один источник** — [Kaspersky](https://www.kaspersky.com/about/press-releases/kaspersky-warns-of-a-surge-in-potentially-malicious-apps-posing-as-vpns) (`kaspersky-vpn-surge-2024`).

**Чем это грозит.** Ваш интернет-канал и батарея расходуются на чужой трафик; действия, совершённые с вашего IP-адреса, могут выглядеть как ваши; при этом приложение может не сообщать, что именно передаёт через устройство. Признак не всегда виден — но лишние разрешения, отсутствие внятного издателя и «бесплатность» повышают риск.

## Как читать карточку приложения и проверить его до установки

1. **Издатель.** Посмотрите в карточке Google Play или App Store имя разработчика и сайт. Сверьте его с сайтом сервиса и с политикой конфиденциальности. Безымянный издатель с одним приложением и сайтом на бесплатном домене — причина пропустить.
2. **Раздел «Безопасность данных» (Google Play).** Там разработчик обязан указать, какие данные собирает и передаёт, включая через сторонние SDK, шифруются ли они при передаче и можно ли запросить удаление ([Data safety](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en), `play-data-safety`). Пустой раздел и противоречия с политикой — риск.
3. **Разрешения.** Нормально: VPN-разрешение. Подозрительно: доступ к уведомлениям, специальным возможностям, администратор устройства, контакты, SMS, список установленных приложений без объяснения, просьбы установить сертификат или профиль. Сверьтесь с [«Телефон за 15 минут»](fam-phone.html).
4. **Обновления и история.** Приложение, которое не обновлялось годами, и сервис, который скрывал инциденты, — плохие признаки. Посмотрите [инциденты с VPN-сервисами](vpn-incidents.html).
5. **Аудит и открытость.** Независимый отчёт с датой и охватом лучше, чем надпись «no logs» на сайте. Открытый код клиента проверить проще, чем закрытый, но и его нужно сверять с тем, что реально установлено в магазине.
6. **Альтернатива — встроенный клиент с конфигурацией.** На iPhone и iPad стандартные IKEv2, L2TP over IPsec и Cisco IPsec настраиваются без сторонних приложений, если организация или провайдер выдал конфигурацию ([Apple](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web), `apple-vpn-overview`). На Android есть встроенный VPN-клиент и always-on VPN ([Android Developers](https://developer.android.com/develop/connectivity/vpn), `android-vpn-guide`). Это меньше стороннего кода в устройстве, но конфигурацию всё равно берите только у того, кому доверяете.
7. **Не ставьте APK по ссылке из чата.** Приложение с VPN-разрешением из переписки или с файлопомойки — способ отдать весь трафик неизвестному коду. Это правило важнее выбора протокола.

::: {.profile .elevated}
### Что добавить при повышенном профиле

- **Проверять разрешения и SDK по факту:** состав установленного приложения, домены, к которым оно обращается, и наличие proxy-библиотек.
- **Не ставить на рабочие устройства личные VPN-приложения** и не пускать рабочий трафик через личный туннель.
- **Считать VPN-разрешение равным доступу к сети всего устройства** при оценке риска установки.
- **Самому настраивать DNS и проверять утечки** до включения всегда включённого VPN.
- **Удалять незнакомые VPN-конфигурации и профили** сразу после обнаружения и проверять журнал установок.
:::

## Чек-листы

### P0

- [ ] Не давать VPN-приложению разрешения на уведомления, специальные возможности и права администратора без крайней необходимости.
- [ ] Не устанавливать сертификат доверия и не загружать профиль по ссылке из рекламы, чата или «инструкции».
- [ ] Проверять в настройках телефона, какие VPN-приложения и профили активны; незнакомые — удалить.
- [ ] Не устанавливать VPN-приложение из APK-файла вне магазина.
- [ ] Не вводить банковские данные и пароли, если сайт открыт через сомнительный бесплатный VPN с рекламой.

### P1

- [ ] Прочитать раздел «Безопасность данных» и политику конфиденциальности до установки.
- [ ] Оставить приложению только разрешение VPN и необходимый минимум.
- [ ] Сравнить издателя в магазине с официальным сайтом сервиса.
- [ ] Проверить, какие VPN-профили установлены на iPhone/iPad в «Настройки → Основные → VPN и управление устройством».
- [ ] Проверить расход трафика и батареи после установки VPN-приложения.

### P2

- [ ] Проверить клиент на открытый код и независимый аудит.
- [ ] Для организации использовать встроенный клиент с выданной конфигурацией вместо стороннего приложения.
- [ ] Периодически сверять список разрешений и обновлений установленного VPN-клиента.

## См. также

- [VPN: риски и безопасное использование](vpn.html) — что VPN даёт и как выбирать без рекламы.
- [Инциденты с VPN-сервисами](vpn-incidents.html) — утечки, «no logs» и proxyware.
- [Сеть и периметр](network.html) — DNS, провайдер и публичный Wi-Fi.
- [Телефон за 15 минут](fam-phone.html) — разрешения и профили на телефоне.

## Первичные источники

- Android Developers: [VPN (VpnService)](https://developer.android.com/develop/connectivity/vpn) (`provenance/sources.json`: `android-vpn-guide`), [Best practices for unique identifiers](https://developer.android.com/identity/user-data-ids) (`android-user-data-ids`).
- Apple: [VPN overview for Apple device deployment](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web) (`apple-vpn-overview`), [NEPacketTunnelProvider](https://developer.apple.com/documentation/networkextension/nepackettunnelprovider) (`apple-nepackettunnelprovider`).
- Ядро Linux: [Universal TUN/TAP device driver](https://docs.kernel.org/networking/tuntap.html) (`kernel-tuntap`).
- Google Play: [Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en) (`play-data-safety`), [Device and Network Abuse](https://support.google.com/googleplay/android-developer/answer/16559646?hl=en) (`play-device-network-abuse`).
- NDSS 2022: [VPNInspector (VPNalyzer): Systematic Investigation of the VPN Ecosystem](https://www.ndss-symposium.org/wp-content/uploads/2022-285-paper.pdf) (`vpn-inspector-ndss-2022`).
- Инциденты: [Comparitech об UFO VPN](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/) (`comparitech-ufo-vpn-2020`), [ESET / WeLiveSecurity о семи сервисах](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/) (`eset-seven-vpn-leak-2020`), [HIBP о SuperVPN/GeckoVPN](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN) (`hibp-supervpn-geckovpn`), [Kaspersky о SuperVPN/GeckoVPN/ChatVPN](https://www.kaspersky.com/blog/supervpn-geckovpn-chatvopn-leak/39029/) (`kaspersky-supervpn-leak-2021`), [HIBP о SplitVPN](https://haveibeenpwned.com/Breach/SplitVPN) (`hibp-splitvpn`), [Bitdefender о SplitVPN](https://www.bitdefender.com/en-us/blog/hotforsecurity/splitvpn-breach-58-million-connection-logs) (`bitdefender-splitvpn-2026`), [heise о 911 S5](https://www.heise.de/en/news/Largest-botnet-ever-911-S5-Suspect-arrested-9740951.html) (`heise-911s5-2024`), [Kaspersky о бесплатных VPN и ботнете](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`), [SecurityWeek о Proxylib](https://www.securityweek.com/vpn-apps-on-google-play-turn-android-devices-into-proxies/) (`securityweek-proxylib-2024`), [Kaspersky о росте вредоносных «VPN»](https://www.kaspersky.com/about/press-releases/kaspersky-warns-of-a-surge-in-potentially-malicious-apps-posing-as-vpns) (`kaspersky-vpn-surge-2024`), [ZDNET о NordVPN](https://www.zdnet.com/article/nordvpn-confirms-data-center-breach/) (`zdnet-nordvpn-breach-2019`), [Ars Technica о ключах NordVPN](https://arstechnica.com/information-technology/2019/10/hackers-steal-secret-crypto-keys-for-nordvpn-heres-what-we-know-so-far/) (`ars-nordvpn-keys-2019`).

_Проверено 25.12.2026._
