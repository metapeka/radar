# VPN: риски и безопасное использование

> VPN — это инструмент смены доверенного посредника, а не «режим невидимости». Он шифрует канал до VPN-сервера и скрывает ваш адрес от сайтов, но провайдер VPN видит ваш трафик не хуже оператора связи, а бесплатный сервис почти всегда оплачен вашими данными или чужим доступом к устройству.

::: {.callout .note}
**Как читать.** Статусы: **Подтверждено** — два независимых источника или документация вендора; **Один источник** — одна публикация; **Оценка** — наш вывод из фактов. Факты и ссылки сверены 25.12.2026. Это не юридическая консультация и не рейтинг: мы не рекомендуем конкретные VPN и не учим обходить блокировки.
:::

## Коротко

- VPN защищает канал между устройством и VPN-сервером от перехвата в чужой сети и скрывает ваш IP от сайтов — если туннель действительно работает и не течёт.
- Тот, кто управляет VPN-сервером, видит домены, IP-адреса назначения, время и объём передачи. Содержимое HTTPS закрыто, метаданные — нет.
- У «бесплатного» VPN есть стоимость: реклама, сбор и продажа данных, использование вашего устройства как чужой прокси-точки.
- «No logs» — заявление в политике, а не проверенный факт: в реальных делах провайдеры находили журналы по запросу властей, а у других журналы утекали с незащищённого сервера.
- Приложение с VPN-разрешением контролирует весь IP-трафик устройства. Подробности — на странице [что может VPN-приложение](vpn-apps.html).
- Разобранные случаи со ссылками и уровнями уверенности — на странице [инциденты с VPN-сервисами](vpn-incidents.html).

## Что VPN реально даёт и чего не даёт

| Ситуация | Что даёт VPN | Чего не даёт | Уверенность |
|---|---|---|---|
| Перехват в публичной сети или у недоверенного Wi-Fi | Шифрует канал от устройства до VPN-сервера | Не защищает от фишинга и поддельного сайта: адрес и сертификат всё равно проверяет человек | Документация Android; оценка |
| Оператор связи видит, куда вы ходите | Вместо доменов внутри туннеля оператор видит адрес VPN-сервера; при encrypted DNS — ещё меньше | Факт подключения к VPN и объём трафика не скрыть | Оценка |
| Сайт видит ваш домашний IP | Сайт видит IP VPN-сервера, а не ваш | Cookie, вход в аккаунт и отпечаток браузера связывают визиты с вами | Оценка |
| Авария туннеля, утечки DNS и IPv6 | Не всегда: в исследовании 80 настольных VPN (2022) у 26 были утечки при сбое туннеля, у 8 — DNS-утечки, у 5 — утечка IPv6 к оператору; у 10 утечки были даже в «самой безопасной» настройке, у 6 — при включённом kill switch | Требуется проверка конкретной связки клиента и устройства | Подтверждено (NDSS 2022, прямое измерение) |
| Вредоносное приложение на устройстве | Ничего | VPN не мешает приложению, которому вы дали разрешения, читать экран, уведомления и файлы | Оценка |
| «Бесплатный VPN» от неизвестного издателя | Может добавить риск: реклама, сбор метаданных, утечка журналов, чужая прокси-точка | Не является благотворительностью: серверы и трафик кто-то оплачивает | Подтверждено (разобрано ниже и в [инцидентах](vpn-incidents.html)) |

Технически VPN на Android — это служба `VpnService`, которая читает исходящие IP-пакеты из локального интерфейса, шифрует их и отправляет на шлюз, а входящие возвращает в систему. Маршруты и DNS-серверы задаёт само приложение; разрешение на VPN пользователь подтверждает в системном диалоге. Один профиль может держать только одно активное VPN-подключение. Подробнее — в [документации Android](https://developer.android.com/develop/connectivity/vpn) (`android-vpn-guide`).

На iPhone и iPad VPN встроен в систему: стандартные протоколы IKEv2, L2TP over IPsec и Cisco IPsec подключаются без сторонних приложений, а собственные решения работают через Network Extension. Для управляемых устройств Apple отдельно описывает VPN On Demand, per-app VPN и Always On VPN. Стороннее приложение с VPN-разрешением умеет больше, чем просто «включить туннель», и ему вы доверяете весь трафик ([VPN overview](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web), `apple-vpn-overview`).

## Чем опасны бесплатные и «копеечные» VPN

Серверы в разных странах, каналы и поддержка стоят денег. Если пользователь не платит, значит, платит кто-то другой или что-то другое. Опасность — не в слове «бесплатный», а в том, что модель дохода почти всегда невидима из приложения.

- **Сбор метаданных и журналов.** UFO VPN обещал не вести логи, но в июле 2020 года 894 ГБ его данных почти три недели лежали в открытом Elasticsearch: пароли в открытом виде, IP-адреса, время подключений, геометки, модель и ОС устройства. Позже утёк и второй набор, более свежий. **Подтверждено** — [Comparitech](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/) (`comparitech-ufo-vpn-2020`) и [ESET / WeLiveSecurity](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/) (`eset-seven-vpn-leak-2020`). Аналогично в феврале 2021 года утекли данные SuperVPN, GeckoVPN и ChatVPN: **Подтверждено** — [Have I Been Pwned](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN) (`hibp-supervpn-geckovpn`) и [Kaspersky](https://www.kaspersky.com/blog/supervpn-geckovpn-chatvopn-leak/39029/) (`kaspersky-supervpn-leak-2021`).
- **Реклама и вставка в трафик.** В данных UFO VPN нашлись домены, с которых бесплатным пользователям вставлялась реклама в браузер. Это **один источник** — [Comparitech](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/).
- **Ваше устройство как чужая прокси-точка.** Участники ботнета 911 S5 ставили бесплатные VPN-приложения (MaskVPN, DewVPN, PaladinVPN, ProxyGate, ShieldVPN, ShineVPN) и не знали, что их компьютеры превращают в прокси для чужих клиентов. Сеть охватывала около 19 млн IP-адресов; подозреваемый арестован в мае 2024 года. **Подтверждено** — [heise](https://www.heise.de/en/news/Largest-botnet-ever-911-S5-Suspect-arrested-9740951.html) (`heise-911s5-2024`) и [Kaspersky](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`). В 2024 году Human Security нашла в Google Play не менее 28 VPN-приложений с библиотекой, превращавшей Android-устройство в жилой прокси-узел; все они были удалены из магазина. **Один источник** — [SecurityWeek](https://www.securityweek.com/vpn-apps-on-google-play-turn-android-devices-into-proxies/) (`securityweek-proxylib-2024`).
- **Вредоносные приложения под видом VPN.** Kaspersky сообщила, что в третьем квартале 2024 года число пользователей, встретивших приложения, выдающие себя за бесплатные VPN, выросло в 2,5 раза по сравнению со вторым кварталом; рост продолжился и в четвёртом. **Один источник** — [пресс-релиз Kaspersky](https://www.kaspersky.com/about/press-releases/kaspersky-warns-of-a-surge-in-potentially-malicious-apps-posing-as-vpns) (`kaspersky-vpn-surge-2024`).
- **Белые марки и общий бэкенд.** Семь «разных» сервисов из утечки 2020 года (UFO VPN, FAST VPN, FREE VPN, SUPER VPN, Flash VPN, Secure VPN, Rabbit VPN) делили один сервер, разработку и получателя платежей. **Один источник** (отчёт vpnMentor в изложении ESET) — [ESET / WeLiveSecurity](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/). HIBP отмечает, что данные SuperVPN и GeckoVPN появились в одном файле вместе с небольшим числом записей FlashVPN, — вероятно, общая платформа; **один источник**, [HIBP](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN).
- **«No logs» как маркетинг.** По запросу ФБР в 2017 году журналы предоставила PureVPN — **Подтверждено** судебным [аффидавитом Минюста США](https://www.justice.gov/archives/opa/press-release/file/1001841/dl) (`doj-lin-affidavit-2017`) и [BleepingComputer](https://www.bleepingcomputer.com/news/security/cyberstalking-suspect-arrested-after-vpn-providers-shared-logs-with-the-fbi/) (`bleeping-purevpn-logs-2017`). В 2018 году TorrentFreak по судебным документам показал, что IPVanish, также обещавший «строгий no-logging», выдал имя, почту, реальный IP и время подключений — **один источник**, [TorrentFreak](https://torrentfreak.com/ipvanish-no-logging-vpn-led-homeland-security-to-comcast-user-180505/) (`torrentfreak-ipvanish-2018`). В 2026 году утекли журналы SplitVPN — **Подтверждено**, [HIBP](https://haveibeenpwned.com/Breach/SplitVPN) (`hibp-splitvpn`) и [Bitdefender](https://www.bitdefender.com/en-us/blog/hotforsecurity/splitvpn-breach-58-million-connection-logs) (`bitdefender-splitvpn-2026`).
- **Взлом инфраструктуры провайдера.** У NordVPN в 2018 году украли приватные ключи, включая ключ сертификата для nordvpn.com и ключ собственного удостоверяющего центра; компания раскрыла инцидент только в октябре 2019 года. Это не значит, что трафик всех пользователей был расшифрован, но ключи позволяли имитировать сайт или сервер. **Подтверждено** — [ZDNET](https://www.zdnet.com/article/nordvpn-confirms-data-center-breach/) (`zdnet-nordvpn-breach-2019`) и [Ars Technica](https://arstechnica.com/information-technology/2019/10/hackers-steal-secret-crypto-keys-for-nordvpn-heres-what-we-know-so-far/) (`ars-nordvpn-keys-2019`).

::: {.callout .warning}
«Бесплатный VPN» — это в первую очередь бизнес-модель на ваших данных и ресурсах устройства. Если вы не можете объяснить, кто платит за серверы и каналы, считайте, что платите вы — данными, рекламой и доступом к своей сети. То же касается «копеечной» подписки неизвестного издателя: цена сама по себе ничего не гарантирует.
:::

## Как выбрать VPN, не доверяя рекламе

Выбор — это проверка заявлений. Ни один критерий ниже не является гарантией, но вместе они отсекают очевидно сомнительные варианты.

| Что проверить | Хороший признак | Тревожный признак |
|---|---|---|
| Издатель и владелец | В карточке магазина указан тот же издатель, что на сайте, и понятное юрлицо | Безымянный разработчик, сайт без владельца, приложение меняет издателя |
| Политика конфиденциальности | Конкретно перечислено, какие данные и как долго хранятся | Только слово «no logs» и обещания без деталей |
| Независимый аудит | Отчёт с датой, охватом и именем аудитора, а не выдержка из маркетинга | Ссылка на «аудит» без документа или отчёт старше нескольких лет без повторной проверки |
| Клиент и протоколы | Понятно, какие протоколы используются и что клиент делает с DNS | «Секретный улучшенный протокол», закрытый код и отказ объяснять, как работает туннель |
| Разрешения приложения | VPN-разрешение и минимум остальных | Доступ к уведомлениям, специальным возможностям, администратору устройства или просьба установить сертификат — без понятной причины |
| Цена и модель | Понятно, за что и сколько вы платите | «Навсегда бесплатно», «безлимит за копейки», доход только от партнёрских ссылок |
| История | Известные инциденты раскрыты и объяснены, клиенты предупреждены | Инциденты замалчивались или компания отрицала очевидное |
| Заявление в Google Play | Раздел «Безопасность данных» заполнен и совпадает с политикой | Раздел пуст или противоречит тому, что приложение просит у системы |

**Почему «просто нажать Бесплатный VPN» — плохая идея.** Приложение с VPN-разрешением получает весь IP-трафик устройства, а на телефоне через него идут банк, почта и мессенджеры. Проверить код и серверы такого приложения вы не можете. Google Play требует, чтобы разработчик раскрывал сбор и передачу данных, включая сторонние SDK, и запрещает несанкционированный доступ к устройству, сети и загрузку исполняемого кода из других источников ([Data safety](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en), `play-data-safety`; [Device and Network Abuse](https://support.google.com/googleplay/android-developer/answer/16559646?hl=en), `play-device-network-abuse`), но эти правила не проверяют за вас добросовестность конкретного сервиса.

## Как безопасно использовать VPN

### Когда VPN уместен

- В чужой сети: гостиница, кафе, аэропорт, съёмная квартира — как дополнительный слой поверх HTTPS, а не вместо него.
- Когда вы не доверяете оператору связи или сети, но не совершаете через VPN критичных входов без необходимости.
- Как корпоративный туннель для рабочих задач, выданный организацией.

VPN не делает вас анонимным: сайт видит IP VPN-сервера, но та же учётная запись, cookie и платёж указывают на вас. Он не защищает от фишинга, вредоносного приложения и угона аккаунта.

### Чего не делать

- **Не устанавливайте сертификаты, профили и «конфигурации» по просьбе сайта, из чата или от «менеджера».** Сертификат доверия позволяет расшифровывать HTTPS на устройстве, а профиль на iPhone/iPad — управлять VPN-подключениями. Настройка VPN на Apple — это настройки устройства или приложение провайдера, а не файл из переписки ([VPN overview](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web), `apple-vpn-overview`).
- **Не считайте VPN заменой проверки адреса.** Поддельный сайт с валидным сертификатом работает и через VPN.
- **Не отключайте проверку TLS и не ставьте сомнительные прокси** ради «ускорения».
- **Не используйте один и тот же бесплатный VPN на всех устройствах**, если не можете проверить его издателя и разрешения.

### Kill switch и утечки

Kill switch обещает перекрыть трафик, если туннель упал. Исследование VPNInspector (VPNalyzer) на 80 настольных VPN (NDSS 2022) показывает, что механизм не универсален: у 26 провайдеров были утечки при сбое туннеля, у 8 — утечки DNS, у 10 — утечки даже в «самой безопасной» настройке, у 6 — при включённом kill switch ([VPNInspector (VPNalyzer)](https://www.ndss-symposium.org/wp-content/uploads/2022-285-paper.pdf), `vpn-inspector-ndss-2022`; **Подтверждено** — прямое измерение в рецензируемой работе).

Что делать читателю: после настройки проверить, что при отключении сети или смене Wi-Fi трафик не идёт мимо туннеля; не считать наличие переключателя «Kill switch» в приложении доказательством защиты. DNS-запросы — отдельная уязвимая точка: если они уходят мимо туннеля, оператор или сеть всё равно видят домены.

### «Всегда включён» на телефоне

- **Android:** система поддерживает Always-on VPN с Android 7.0 — VPN-служба может запускаться при загрузке и работать постоянно, пока устройство включено. Включайте этот режим только для того приложения, чьи разрешения и издателя вы проверили: оно будет получать трафик всё время ([документация Android](https://developer.android.com/develop/connectivity/vpn), `android-vpn-guide`).
- **iPhone и iPad:** всегда включённые туннели и VPN On Demand описаны у Apple для управляемых конфигураций; per-app VPN ограничивает туннель только нужными приложениями. Незнакомый профиль в «Настройки → Основные → VPN и управление устройством» — повод удалить его и разобраться, откуда он взялся ([Apple](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web), `apple-vpn-overview`).

### Отдельный браузер или профиль

Если на телефоне или компьютере критичные аккаунты и повседневный серфинг живут вместе, VPN не мешает сайтам склеивать вас по cookie. Отдельный браузерный профиль или отдельное приложение-браузер для таких аккаунтов уменьшает связывание, но не делает вас анонимным и не заменяет менеджер паролей. Подробнее — [Браузеры](browsers.html).

::: {.profile .elevated}
### Что добавить при повышенном профиле

- **Отдельное устройство или профиль** для критичных действий; не смешивать рабочие и личные туннели.
- **Проверять провайдера по аудиту, юрисдикции и истории инцидентов**, а не по отзывам и партнёрским рейтингам.
- **Проверять утечки на своём устройстве**: DNS, IPv6, WebRTC и поведение при разрыве туннеля — для конкретной версии клиента и ОС.
- **Не полагаться на VPN как на единственный барьер**: обновления, шифрованный DNS, менеджер паролей и второй фактор важнее.
- **Для рабочих задач — только VPN организации**; случайный клиент из магазина не согласуйте с владельцем инфраструктуры.
:::

## Чек-листы

### P0

- [ ] Не устанавливать VPN по ссылке из чата, пуша или рекламы — только из магазина приложений.
- [ ] Проверить, кто издатель приложения и совпадает ли он с сайтом сервиса.
- [ ] Не устанавливать сертификаты, профили и «конфигурации» по просьбе сайта или незнакомого человека.
- [ ] Не входить в банк и госуслуги на публичном Wi-Fi без крайней необходимости: VPN не защищает от фишинга.
- [ ] Если не можете объяснить, кто платит за серверы «бесплатного» VPN, — удалить его.

### P1

- [ ] Сверить политику конфиденциальности и раздел «Безопасность данных» в Google Play: какие данные собираются и передаются третьим сторонам.
- [ ] Оставить приложению VPN-разрешение и минимум остальных; доступ к уведомлениям, специальным возможностям и права администратора — повод удалить.
- [ ] Проверить, что защита от утечек DNS и kill switch работают: отключить сеть и посмотреть, идёт ли трафик мимо туннеля.
- [ ] Включить «Всегда включённый VPN» на телефоне только для проверенного приложения.
- [ ] Держать критичные аккаунты в отдельном браузерном профиле.

### P2

- [ ] Проверить, есть ли независимый аудит и открыт ли код клиента.
- [ ] Отслеживать инциденты сервиса и его реакцию на них.
- [ ] Для работы использовать VPN, выданный организацией, а не случайный клиент.

## См. также

- [Что может VPN-приложение на телефоне и компьютере](vpn-apps.html) — трафик, метаданные, разрешения, сторонние SDK и proxyware.
- [Инциденты с VPN-сервисами](vpn-incidents.html) — проверенные случаи и уроки.
- [Сеть и периметр](network.html) — провайдер, DNS и публичный Wi-Fi.
- [Телефон за 15 минут](fam-phone.html) — базовые разрешения и профили на телефоне.

## Первичные источники

- Android Developers: [VPN (VpnService и VpnService.Builder)](https://developer.android.com/develop/connectivity/vpn) (`provenance/sources.json`: `android-vpn-guide`).
- Android Developers: [Best practices for unique identifiers](https://developer.android.com/identity/user-data-ids) (`android-user-data-ids`).
- Apple: [VPN overview for Apple device deployment](https://support.apple.com/guide/deployment/vpn-overview-depae3d361d0/web) (`apple-vpn-overview`).
- Google Play: [Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en) (`play-data-safety`), [Device and Network Abuse](https://support.google.com/googleplay/android-developer/answer/16559646?hl=en) (`play-device-network-abuse`).
- NDSS 2022: [VPNInspector (VPNalyzer): Systematic Investigation of the VPN Ecosystem](https://www.ndss-symposium.org/wp-content/uploads/2022-285-paper.pdf) (`vpn-inspector-ndss-2022`).
- Инциденты и отчёты: [Comparitech об UFO VPN](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/) (`comparitech-ufo-vpn-2020`), [ESET / WeLiveSecurity о семи сервисах](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/) (`eset-seven-vpn-leak-2020`), [HIBP о SuperVPN/GeckoVPN](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN) (`hibp-supervpn-geckovpn`), [Kaspersky о SuperVPN/GeckoVPN/ChatVPN](https://www.kaspersky.com/blog/supervpn-geckovpn-chatvopn-leak/39029/) (`kaspersky-supervpn-leak-2021`), [heise о 911 S5](https://www.heise.de/en/news/Largest-botnet-ever-911-S5-Suspect-arrested-9740951.html) (`heise-911s5-2024`), [Kaspersky о бесплатных VPN и ботнете](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`), [SecurityWeek о Proxylib](https://www.securityweek.com/vpn-apps-on-google-play-turn-android-devices-into-proxies/) (`securityweek-proxylib-2024`), [Kaspersky о росте вредоносных «VPN»](https://www.kaspersky.com/about/press-releases/kaspersky-warns-of-a-surge-in-potentially-malicious-apps-posing-as-vpns) (`kaspersky-vpn-surge-2024`), [DOJ: аффидавит по делу Лина](https://www.justice.gov/archives/opa/press-release/file/1001841/dl) (`doj-lin-affidavit-2017`), [BleepingComputer о PureVPN](https://www.bleepingcomputer.com/news/security/cyberstalking-suspect-arrested-after-vpn-providers-shared-logs-with-the-fbi/) (`bleeping-purevpn-logs-2017`), [TorrentFreak об IPVanish](https://torrentfreak.com/ipvanish-no-logging-vpn-led-homeland-security-to-comcast-user-180505/) (`torrentfreak-ipvanish-2018`), [ZDNET о NordVPN](https://www.zdnet.com/article/nordvpn-confirms-data-center-breach/) (`zdnet-nordvpn-breach-2019`), [Ars Technica о ключах NordVPN](https://arstechnica.com/information-technology/2019/10/hackers-steal-secret-crypto-keys-for-nordvpn-heres-what-we-know-so-far/) (`ars-nordvpn-keys-2019`), [HIBP о SplitVPN](https://haveibeenpwned.com/Breach/SplitVPN) (`hibp-splitvpn`), [Bitdefender о SplitVPN](https://www.bitdefender.com/en-us/blog/hotforsecurity/splitvpn-breach-58-million-connection-logs) (`bitdefender-splitvpn-2026`).

_Проверено 25.12.2026; полный список инцидентов с датами и статусами — на странице [инциденты](vpn-incidents.html)._
