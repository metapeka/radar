# Инциденты с VPN-сервисами

> Разобранные случаи, когда VPN-сервис или VPN-приложение причинили вред пользователям: утечки «безлоговых» баз, журналы по запросу властей, взлом инфраструктуры, бесплатные VPN в роли ботнета и чужие прокси. Только проверенные факты, с датами, ссылками и уровнем уверенности.

::: {.callout .note}
**Как читать.** Статусы: **Подтверждено** — два независимых источника или документация вендора/регулятора; **Один источник** — одна публикация; **Оценка** — наш вывод из фактов. Даты — дата события или первой публикации. Это разбор для читателя, а не рейтинг сервисов: мы не рекомендуем конкретные VPN. Факты сверены 25.12.2026.
:::

## Коротко

- **«No logs» — заявление в политике, а не факт.** В 2017 году записи PureVPN помогли ФБР установить подозреваемого в преследовании, хотя сервис обещал не вести журналы; в 2018 году судебные документы показали, что IPVanish выдавал данные подписчика.
- **У «бесплатных» VPN данные утекали с незащищённых серверов.** UFO VPN (2020, 894 ГБ без пароля), SuperVPN/GeckoVPN/ChatVPN (2021, около 20–21 млн записей), SplitVPN (2026, утечка базы и, по данным Bitdefender, ~58 млн записей о подключениях).
- **Бесплатный VPN бывал частью ботнета.** 911 S5 (около 19 млн IP-адресов) строился на приложениях MaskVPN, DewVPN, PaladinVPN, ProxyGate, ShieldVPN и ShineVPN.
- **VPN-приложение из магазина — не гарантия.** В 2024 году в Google Play нашли VPN-приложения, превращавшие телефон в чужую прокси-точку (библиотека ProxyLib и SDK LumiApps).
- **Взлом инфраструктуры** NordVPN (2018, раскрыт в 2019) показал: кража ключей не расшифровывает весь трафик, но позволяет подделывать сайт и серверы провайдера.
- Общий вывод: вы доверяете весь трафик всему приложению и его владельцу. Выбирать нужно по поведению и документам, а не по слову «бесплатный» или «no logs» — критерии и правила есть в [VPN: риски и безопасное использование](vpn.html) и [что может VPN-приложение](vpn-apps.html).

## Хронология

| Когда | Что случилось | Уверенность | Источник |
|---|---|---|---|
| 2015, 2018 | Hola VPN: пользователи бесплатной версии становились выходными узлами сети Luminati, которая продавала доступ к их соединениям; в 2015-м — уязвимости и обвинения в продаже трафика, в 2018-м — отчёт Trend Micro об отсутствии шифрования и утечке IP | Подтверждено (продажа доступа через Luminati); один источник (детали Trend Micro) | [Kaspersky](https://www.kaspersky.com/blog/misadventures-with-hola-service-or-a-lot-of-strings-attached/4048/) (`kaspersky-hola-2015`), [ZDNET](https://www.zdnet.com/article/researchers-slam-hola-vpn-over-absent-encryption-user-ip-leaks/) (`zdnet-hola-2018`) |
| 2017 | PureVPN и WANSecurity предоставили ФБР записи о подключениях по делу о преследовании, хотя PureVPN заявлял об отсутствии логов | Подтверждено | [Аффидавит Минюста США](https://www.justice.gov/archives/opa/press-release/file/1001841/dl) (`doj-lin-affidavit-2017`), [BleepingComputer](https://www.bleepingcomputer.com/news/security/cyberstalking-suspect-arrested-after-vpn-providers-shared-logs-with-the-fbi/) (`bleeping-purevpn-logs-2017`) |
| 2016–2018 | IPVanish (тогда Highwinds): по судебному запросу 2016 года выдал имя, почту, детали подписки, реальный IP подписчика и время его подключений к IRC-сети, несмотря на «no-logging» | Один источник | [TorrentFreak](https://torrentfreak.com/ipvanish-no-logging-vpn-led-homeland-security-to-comcast-user-180505/) (`torrentfreak-ipvanish-2018`) |
| 2018 | NordVPN: взлом сервера в дата-центре в Финляндии, украдены приватные ключи; раскрыто только в октябре 2019 года | Подтверждено | [ZDNET](https://www.zdnet.com/article/nordvpn-confirms-data-center-breach/) (`zdnet-nordvpn-breach-2019`), [Ars Technica](https://arstechnica.com/information-technology/2019/10/hackers-steal-secret-crypto-keys-for-nordvpn-heres-what-we-know-so-far/) (`ars-nordvpn-keys-2019`) |
| 2020 | UFO VPN: 894 ГБ данных в открытом Elasticsearch почти три недели, включая пароли в открытом виде, IP, время и геометки | Подтверждено | [Comparitech](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/) (`comparitech-ufo-vpn-2020`), [ESET / WeLiveSecurity](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/) (`eset-seven-vpn-leak-2020`) |
| 2021 | SuperVPN, GeckoVPN, ChatVPN: базы выставлены на продажу на хакерском форуме; почты, страна входа, время, модель, IMSI, серийный номер | Подтверждено | [HIBP](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN) (`hibp-supervpn-geckovpn`), [Kaspersky](https://www.kaspersky.com/blog/supervpn-geckovpn-chatvopn-leak/39029/) (`kaspersky-supervpn-leak-2021`) |
| 2024 | ProxyLib: не менее 28 VPN-приложений в Google Play превращали Android-устройства в жилые прокси; приложения удалены, позже появлялись в APKPure | Подтверждено (кампания); один источник (детали Human Security) | [SecurityWeek](https://www.securityweek.com/vpn-apps-on-google-play-turn-android-devices-into-proxies/) (`securityweek-proxylib-2024`), [Kaspersky](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`) |
| 2024 | 911 S5: ботнет из около 19 млн IP-адресов работал с 2014 по 2022 год на бесплатных VPN-приложениях; подозреваемый арестован | Подтверждено | [heise](https://www.heise.de/en/news/Largest-botnet-ever-911-S5-Suspect-arrested-9740951.html) (`heise-911s5-2024`), [Kaspersky](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`) |
| 2024 | Рост приложений, выдающих себя за бесплатные VPN: в III квартале 2024 года число встретивших их пользователей выросло в 2,5 раза к II кварталу | Один источник | [Kaspersky](https://www.kaspersky.com/about/press-releases/kaspersky-warns-of-a-surge-in-potentially-malicious-apps-posing-as-vpns) (`kaspersky-vpn-surge-2024`) |
| 2026 | SplitVPN (бывший NotVPN): утечка базы о пользователях, устройствах, платежах и подключениях; 865 тыс. уникальных почт по данным HIBP | Подтверждено (утечка); один источник (58 млн записей) | [HIBP](https://haveibeenpwned.com/Breach/SplitVPN) (`hibp-splitvpn`), [Bitdefender](https://www.bitdefender.com/en-us/blog/hotforsecurity/splitvpn-breach-58-million-connection-logs) (`bitdefender-splitvpn-2026`) |

## Утечки баз и журналов

### UFO VPN (2020)

В июле 2020 года исследователь Боб Дьяченко из Comparitech нашёл в открытом доступе кластер Elasticsearch без пароля: 894 ГБ данных, среди которых — пароли в открытом виде, токены сессий, IP-адреса устройств и VPN-серверов, время подключений, геометки, характеристики устройства и ОС, а также домены, с которых бесплатным пользователям вставлялась реклама в браузер. Сервер был доступен почти три недели: проиндексирован 27 июня, обнаружен 1 июля, закрыт 15 июля и снова открыт 20 июля с более свежими данными. Компания заявляла, что данные «анонимны» и утечки нет; исследователь с этим не согласился. **Подтверждено** — [Comparitech](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/) и [ESET / WeLiveSecurity](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/).

ESET со ссылкой на vpnMentor описывала ту же историю шире: семь сервисов (UFO VPN, FAST VPN, FREE VPN, SUPER VPN, Flash VPN, Secure VPN, Rabbit VPN) оставили 1,2 ТБ данных на общем сервере, затронув потенциально до 20 млн пользователей; сервисы, вероятно, использовали общий код, сервер и получателя платежей. Это уже пример «белых марок» — разных названий под одним бэкендом (**один источник**, [ESET](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/)).

**Чему учит:** «не ведём логи» на сайте не мешает хранить пароли и журналы подключений; общий сервер у нескольких брендов означает общий риск для всех.

### SuperVPN, GeckoVPN, ChatVPN (2021)

В феврале 2021 года утекли данные «бесплатных» VPN-сервисов. Have I Been Pwned внесла утечку 28 февраля 2021 года: больше 20 млн записей, затронуты 20,3 млн уникальных адресов; в данных — почты, страна входа, дата и время каждого входа, марка и модель устройства, IMSI и серийный номер. Часть записей из того же файла относилась к FlashVPN, что указывает на общую платформу (**один источник**, [HIBP](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN)).

Kaspersky 16 марта 2021 года, со ссылкой на CyberNews, писала о базах SuperVPN, GeckoVPN и ChatVPN (21 млн человек), выставленных на продажу на хакерском форуме: почты и пароли (в первых двух сервисах — хешированные, в ChatVPN — открытым текстом), полные имена, страна и платёжные данные; IP-адреса не утекали; продавец воспользовался ошибкой конфигурации серверов с заводскими логинами и паролями. HIBP подтверждает инцидент. **Подтверждено** — [HIBP](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN) и [Kaspersky](https://www.kaspersky.com/blog/supervpn-geckovpn-chatvopn-leak/39029/) (число записей источники приводят разное: 20,3 млн адресов у HIBP и 21 млн человек у CyberNews/Kaspersky).

**Чему учит:** заводские пароли на серверах и открытые бэкапы сводят «no logs» на нет; по утекшим данным видно устройство — модель, IMSI, серийный номер.

### SplitVPN (2026)

В июле 2026 года утекла база VPN-сервиса SplitVPN (ранее NotVPN), который, по описанию Bitdefender, был популярен в России и других странах для обхода ограничений. Have I Been Pwned: 865,3 тыс. уникальных адресов почты, IP-адреса, страна пользователя, частичные данные банковских карт (первые 6 и последние 4 цифры и срок действия), данные об устройстве; утечка внесена в HIBP 1 августа 2026 года. **Подтверждено** — [HIBP](https://haveibeenpwned.com/Breach/SplitVPN).

Bitdefender 30 июля 2026 года описала 17-гигабайтовую SQL-базу, которую продавал злоумышленник: 23,4 млн записей о пользователях, 13,6 млн — об устройствах, 2,6 млн — о платежах и почти 58 млн записей о том, когда конкретное устройство подключалось к VPN-серверу (июнь 2025 — 21 июля 2026). Содержимое посещённых сайтов эти записи не раскрывают, но связывают устройство и аккаунт с конкретным сервером в конкретное время. На момент публикации SplitVPN утечку публично не подтверждал. **Утечка — подтверждено** (HIBP и Bitdefender), **цифра 58 млн записей и детали базы — один источник** ([Bitdefender](https://www.bitdefender.com/en-us/blog/hotforsecurity/splitvpn-breach-58-million-connection-logs)).

**Чему учит:** «no logs» опровергается таблицей подключений; утечка почт и частичных данных карт — готовый материал для фишинга и мошенничества.

## «No logs» против суда

### PureVPN и WANSecurity (2017)

В деле о киберсталкинге Райана Лина ФБР получило записи о подключениях от двух VPN-провайдеров — PureVPN и WANSecurity. Аффидавит агента ФБР (дело 17-MJ-4251-DHH, подписан 3 октября 2017 года) прямо описывает, как по записям PureVPN установили, что одни и те же почтовые аккаунты заходили с IP-адреса WANSecurity, а сервис PureVPN смог определить, что один клиент подключался с двух исходных адресов — домашнего и рабочего. BleepingComputer в статье от 7 октября 2017 года отметила, что PureVPN рекламировал отсутствие логов. **Подтверждено** — [аффидавит Минюста США](https://www.justice.gov/archives/opa/press-release/file/1001841/dl) (`doj-lin-affidavit-2017`) и [BleepingComputer](https://www.bleepingcomputer.com/news/security/cyberstalking-suspect-arrested-after-vpn-providers-shared-logs-with-the-fbi/) (`bleeping-purevpn-logs-2017`).

**Чему учит:** журналы подключений существуют и выдаются по законному запросу; «no logs» из политики не защищает от повестки.

### IPVanish (2016, опубликовано в 2018)

TorrentFreak 5 июня 2018 года разобрал судебные документы 2016 года. 4 мая 2016 года агент Министерства внутренней безопасности США в ходе расследования завёл переписку в IRC с подозреваемым и получил его IP-адрес; тот вёл к Highwinds Network Group — компании, которой тогда принадлежал IPVanish, годами заявлявший о «строгом no-logging». 26 мая Highwinds подтвердила, что адрес принадлежит её VPN-сервису, и заявила: «мы не регистрируем никакой информации об использовании». После повторного обращения и второй повестки от 9 июня 2016 года компания 21 июня передала сведения, позволившие установить подозреваемого: имя, адрес почты, детали его VPN-подписки, реальный IP-адрес от Comcast, а также даты и время его подключения к IRC-сети и отключения от неё, совпавшие с моментами расследуемых сообщений. **Один источник** — [TorrentFreak](https://torrentfreak.com/ipvanish-no-logging-vpn-led-homeland-security-to-comcast-user-180505/) (`torrentfreak-ipvanish-2018`); новый оператор IPVanish (StackPath) от комментариев о прежней команде отказался.

**Чему учит:** «no-logging» в рекламе не означает, что данных нет: компания сперва ответила отказом, но после повестки выдала и данные подписчика, и время сессий.

## Взлом инфраструктуры

### NordVPN (2018, раскрыто в 2019)

В марте 2018 года атакующий получил доступ к серверу в дата-центре в Финляндии, арендованном NordVPN у сторонней компании; по словам NordVPN, он воспользовался небезопасной системой удалённого управления, которую дата-центр установил на сервер и о которой провайдеру VPN не сообщил. Компания подтвердила взлом только 21 октября 2019 года. По данным Ars Technica, журнал команд атакующего указывает на root-доступ; среди трёх утёкших приватных ключей один защищал HTTPS-сертификат сайта nordvpn.com (позволял имитировать сайт или проводить атаку «человек посередине» на посетителей), другой, судя по журналу, относился к собственному удостоверяющему центру NordVPN. NordVPN назвала ключ TLS «истёкшим», хотя, по Ars Technica, он был действителен до октября 2018 года — ещё семь месяцев после взлома; о двух других ключах компания в заявлении не упомянула. Компания заявила, что на сервере не было журналов активности пользователей, а ключи не позволяли расшифровать трафик других серверов. **Подтверждено** — [ZDNET](https://www.zdnet.com/article/nordvpn-confirms-data-center-breach/) (`zdnet-nordvpn-breach-2019`) и [Ars Technica](https://arstechnica.com/information-technology/2019/10/hackers-steal-secret-crypto-keys-for-nordvpn-heres-what-we-know-so-far/) (`ars-nordvpn-keys-2019`); **утверждения компании об отсутствии журналов и о «безвредности» ключей независимо не подтверждены**.

**Чему учит:** провайдер VPN — это инфраструктура, которую тоже взламывают; кража ключей важна не мгновенным взломом трафика, а подрывом доверия к сайту и серверам на месяцы вперёд.

## Бесплатные VPN как чужая прокси-точка

### Hola VPN / Luminati (2015, 2018)

В 2015 году вокруг бесплатного Hola разгорелся скандал: исследователи нашли у Hola множество уязвимостей (раскрытие информации, чтение локальных файлов, удалённое выполнение кода), а также заявили, что компания продаёт доступ к соединениям пользователей через свою коммерческую сеть Luminati. Kaspersky 9 июня 2015 года описывала механику: Luminati продаёт доступ к сети Hola всем желающим — по данным Kaspersky, до 20 долларов за гигабайт; основатель Hola Офер Виленски это фактически подтвердил. Там же упоминается как минимум один случай использования возможностей Hola для DDoS-атаки (**подтверждено** — [Kaspersky](https://www.kaspersky.com/blog/misadventures-with-hola-service-or-a-lot-of-strings-attached/4048/)).

18 декабря 2018 года ZDNET пересказала отчёт Trend Micro (сам отчёт больше не доступен на сайте вендора): по мнению исследователей, Hola — не зашифрованный VPN, а «незашифрованный веб-прокси»; трафик идёт через примерно 1000 выходных узлов в дата-центрах, бесплатные пользователи становятся пирами сети Luminati, которая продаёт их пропускную способность третьим сторонам (цены — от 500 до 10 000 долларов в месяц). Trend Micro добавила Hola в категорию нежелательного ПО. Hola и Luminati назвали отчёт «безответственным» и заявили, что платная версия в peer-сети не участвует. **Продажа доступа к соединениям через Luminati — подтверждено** ([Kaspersky](https://www.kaspersky.com/blog/misadventures-with-hola-service-or-a-lot-of-strings-attached/4048/) и [ZDNET](https://www.zdnet.com/article/researchers-slam-hola-vpn-over-absent-encryption-user-ip-leaks/)); **детали отчёта Trend Micro (отсутствие шифрования, ~1000 узлов, утечка IP) — один источник** (ZDNET).

**Чему учит:** «бесплатно» может означать «вы отдаёте свой интернет-канал в аренду»; действия с вашего IP-адреса будут выглядеть как ваши.

### 911 S5 (2014–2022, арест в мае 2024)

Ботнет 911 S5, по данным ФБР, охватывал около 19 млн IP-адресов примерно в 190–200 странах, работал с 2014 по 2022 год и управлялся примерно 150 контрольными серверами. Организаторы использовали бесплатные VPN-приложения MaskVPN, DewVPN, PaladinVPN, ProxyGate, ShieldVPN и ShineVPN: установившие их устройства становились прокси-серверами для чужих клиентов, что не раскрывалось. Доход оценивался более чем в 99 млн долларов. В мае 2024 года ФБР и партнёры демонтировали инфраструктуру и арестовали подозреваемого (он считается невиновным до решения суда); по данным heise, активы около 30 млн долларов изъяты. **Подтверждено** — [heise](https://www.heise.de/en/news/Largest-botnet-ever-911-S5-Suspect-arrested-9740951.html) (`heise-911s5-2024`) и [Kaspersky](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`).

**Чему учит:** бесплатное VPN-приложение может быть приманкой, чтобы включить ваш компьютер или телефон в чужую сеть.

### ProxyLib, Asocks и LumiApps (2024)

В марте 2024 года Human Security сообщила, что в Google Play нашли не менее 28 VPN-приложений с Golang-библиотекой (ProxyLib), которая превращала Android-устройство в узел сети жилых прокси; приложения связаны с продавцом жилых прокси Asocks и все удалены из магазина. Версия той же библиотеки нашлась в SDK LumiApps, который добавляет функциональность в любой APK. **Кампания — подтверждено** — [SecurityWeek](https://www.securityweek.com/vpn-apps-on-google-play-turn-android-devices-into-proxies/) (`securityweek-proxylib-2024`) и [Kaspersky](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`); **число 28 приложений и связь с Asocks — один источник** (отчёт Human Security в изложении SecurityWeek; сам отчёт автоматической проверке недоступен).

Kaspersky 17 июля 2024 года перечислила затронутые приложения: Lite VPN, Byte Blade VPN, BlazeStride, FastFly VPN, FastFox VPN, FastLine VPN, Oko VPN, Quick Flow VPN, Sample VPN, Secure Thunder, ShineSecure VPN, SpeedSurf, SwiftShield VPN, TurboTrack VPN, TurboTunnel VPN, YellowFlash VPN, VPN Ultra Run VPN и Run VPN. Приложения были удалены из Google Play, но продолжили появляться в сторонних магазинах вроде APKPure под другими именами разработчиков (**один источник** — [Kaspersky](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/)).

**Чему учит:** сторонний SDK получает те же сетевые права, что и VPN-приложение; магазин приложений — канал распространения, а не гарантия безопасности.

### Подделки под бесплатные VPN (2024)

20 ноября 2024 года Kaspersky сообщила, что в III квартале 2024 года число пользователей, встретивших приложения, выдающие себя за бесплатные VPN, выросло в 2,5 раза к II кварталу, и рост продолжился в IV квартале; среди таких приложений — вредоносное ПО. **Один источник** — [пресс-релиз Kaspersky](https://www.kaspersky.com/about/press-releases/kaspersky-warns-of-a-surge-in-potentially-malicious-apps-posing-as-vpns) (`kaspersky-vpn-surge-2024`).

**Чему учит:** спрос на «бесплатный VPN» используют злоумышленники; имя в магазине и слово «VPN» ничего не гарантируют.

## Смежное: FTC против Avast и Jumpshot (2024)

Это не VPN-сервис, а антивирус и браузерные расширения, но случай показывает, как обещание «защитим вас от слежки» может сочетаться с продажей данных. FTC в феврале 2024 года предъявила претензии Avast: через чешскую «дочку» компания собирала данные о просмотре через расширения и антивирус, хранила их бессрочно и продавала без надлежащего уведомления и согласия, при этом рекламируя защиту от сторонней слежки; данные уходили более чем 100 третьим сторонам через её подразделение Jumpshot. Окончательное решение FTC от 27 июня 2024 года запрещает Avast продавать, раскрывать или лицензировать данные о веб-просмотре для рекламы, требует заплатить 16,5 млн долларов, удалить переданные Jumpshot данные и получить явное согласие пользователей перед продажей данных о просмотре сторонних продуктов для рекламы. **Подтверждено** — [FTC](https://www.ftc.gov/news-events/news/press-releases/2024/06/ftc-finalizes-order-avast-banning-it-selling-or-licensing-web-browsing-data-advertising-requiring-it) (`ftc-avast-2024`).

**Чему учит:** слова «приватность» и «защита от слежки» в описании продукта — предмет проверки, а не факт; приговор регулятора важен и для класса продуктов, которые продают безопасность и попутно собирают данные.

## Что общего у всех этих инцидентов

1. **Слово «no logs» не является доказательством.** В одном случае журналы запросил суд (PureVPN, IPVanish), в других — базы нашлись в открытом доступе (UFO VPN, SuperVPN и другие) или были выставлены на продажу (SplitVPN).
2. **Бесплатный VPN почти всегда имеет невидимую цену.** Реклама, сбор данных, продажа трафика пользователей через сети жилых прокси и ботнеты (Hola/Luminati, 911 S5, ProxyLib/LumiApps).
3. **Разные названия могут скрывать одну платформу.** Семь сервисов из утечки 2020 года и три из утечки 2021 года делили или предположительно делили общий бэкенд — один сбой или один сервер задевает всех.
4. **Провайдер VPN — такая же цель, как и оператор связи.** Взлом NordVPN показал цену украденных ключей; утечки происходят на серверах провайдера, а не «где-то в сети».
5. **Приложение — это доверие ко всему его коду.** VPN-разрешение контроля трафика не отменяет рисков приложения: сторонние SDK, просьбы лишних разрешений, установка APK со стороны.
6. **Инциденты всплывают старыми данными.** Судебные документы 2016 года стали известны в 2018-м, взлом NordVPN раскрыт через 19 месяцев. Поэтому «сервис обновился» не отменяет прошлые обещания.

## Что делать читателю

Полные чек-листы выбора и настройки — на страницах [VPN: риски и безопасное использование](vpn.html#чек-листы) и [Что может VPN-приложение](vpn-apps.html#чек-листы). Здесь — действия по мотивам описанных инцидентов.

### P0

- [ ] Если вы пользовались VPN-сервисами из этого разбора (UFO VPN, SuperVPN, GeckoVPN, ChatVPN, MaskVPN, DewVPN, PaladinVPN, ProxyGate, ShieldVPN, ShineVPN, SplitVPN/NotVPN) — удалите приложение и смените пароли, которые в нём использовались.
- [ ] Не считайте «no logs» гарантией: не заводите через бесплатный VPN аккаунты, которые не готовы потерять.
- [ ] Проверьте в настройках телефона активные VPN-профили и удалите незнакомые ([«Телефон за 15 минут»](fam-phone.html)).
- [ ] Не вводите карту на сомнительном VPN: смежные платежные данные уже утекали.

### P1

- [ ] Проверьте почту в [Проверке утечек](breaches.html) и включите второй фактор на почте.
- [ ] Проверьте историю платежей на предмет незнакомых списаний; после утечек вроде SplitVPN упоминания VPN в письмах — повод не доверять им.
- [ ] Сверьте издателя приложения в магазине с официальным сайтом сервиса.

### P2

- [ ] Перед выбором VPN смотрите на независимый аудит, политику, юрисдикцию и историю раскрытых инцидентов, а не на отзывы.
- [ ] Для критичных аккаунтов держите отдельный браузерный профиль и не смешивайте его с бесплатными VPN.

## Что остаётся спорным и неподтверждённым

| Утверждение | Что известно |
|---|---|
| NordVPN: на сервере не было журналов, ключи не могли расшифровать трафик пользователей | Заявления компании из её же сообщения и статьи ZDNET; независимо не проверено |
| Hola: платная версия не участвует в peer-сети, отчёт Trend Micro «безответственный» | Позиция Hola/Luminati в изложении ZDNET; оригинальный отчёт Trend Micro больше не доступен на сайте вендора |
| UFO VPN: данные «анонимны», утечки нет | Заявление компании Comparitech; по исследованию данные повторно идентифицируемы |
| SplitVPN: утечка 58 млн записей о подключениях | Один источник (Bitdefender); на момент публикации сервис утечку не подтверждал |
| 911 S5: подозреваемый виновен | Обвиняемый считается невиновным до решения суда |
| ProxyLib: 28 приложений и связь с Asocks | Отчёт Human Security в изложении SecurityWeek; сам отчёт автоматически не открывается |

## См. также

- [VPN: риски и безопасное использование](vpn.html) — что VPN даёт и как выбирать.
- [Что может VPN-приложение на телефоне и компьютере](vpn-apps.html) — трафик, разрешения, SDK и proxyware.
- [Проверка утечек](breaches.html) — HIBP и что делать после утечки.
- [Телефон за 15 минут](fam-phone.html) — разрешения, профили и VPN на телефоне.
- [Сеть и периметр](network.html) — провайдер, DNS и публичный Wi-Fi.

## Первичные источники

- Минюст США: [аффидавит по делу Райана Лина, 17-MJ-4251-DHH](https://www.justice.gov/archives/opa/press-release/file/1001841/dl) (`doj-lin-affidavit-2017`), [BleepingComputer о PureVPN и WANSecurity](https://www.bleepingcomputer.com/news/security/cyberstalking-suspect-arrested-after-vpn-providers-shared-logs-with-the-fbi/) (`bleeping-purevpn-logs-2017`).
- [TorrentFreak об IPVanish](https://torrentfreak.com/ipvanish-no-logging-vpn-led-homeland-security-to-comcast-user-180505/) (`torrentfreak-ipvanish-2018`).
- [ZDNET о NordVPN](https://www.zdnet.com/article/nordvpn-confirms-data-center-breach/) (`zdnet-nordvpn-breach-2019`), [Ars Technica о ключах NordVPN](https://arstechnica.com/information-technology/2019/10/hackers-steal-secret-crypto-keys-for-nordvpn-heres-what-we-know-so-far/) (`ars-nordvpn-keys-2019`).
- [Comparitech об UFO VPN](https://www.comparitech.com/blog/vpn-privacy/ufo-vpn-data-exposure/) (`comparitech-ufo-vpn-2020`), [ESET / WeLiveSecurity о семи сервисах](https://www.eset.com/blog/en/home-topics/privacy-and-identity-protection/seven-vpn-services-leaked-data-20million-users-report/) (`eset-seven-vpn-leak-2020`).
- [HIBP о SuperVPN и GeckoVPN](https://haveibeenpwned.com/Breach/SuperVPNGeckoVPN) (`hibp-supervpn-geckovpn`), [Kaspersky о SuperVPN, GeckoVPN и ChatVPN](https://www.kaspersky.com/blog/supervpn-geckovpn-chatvopn-leak/39029/) (`kaspersky-supervpn-leak-2021`).
- [Kaspersky о Hola](https://www.kaspersky.com/blog/misadventures-with-hola-service-or-a-lot-of-strings-attached/4048/) (`kaspersky-hola-2015`), [ZDNET о Hola](https://www.zdnet.com/article/researchers-slam-hola-vpn-over-absent-encryption-user-ip-leaks/) (`zdnet-hola-2018`).
- [SecurityWeek о ProxyLib](https://www.securityweek.com/vpn-apps-on-google-play-turn-android-devices-into-proxies/) (`securityweek-proxylib-2024`), [Kaspersky о бесплатных VPN, 911 S5 и ProxyLib](https://www.kaspersky.com/blog/what-is-wrong-with-free-vpn-services/51721/) (`kaspersky-free-vpn-botnet-2024`), [heise о 911 S5](https://www.heise.de/en/news/Largest-botnet-ever-911-S5-Suspect-arrested-9740951.html) (`heise-911s5-2024`).
- [Kaspersky о росте вредоносных «VPN»](https://www.kaspersky.com/about/press-releases/kaspersky-warns-of-a-surge-in-potentially-malicious-apps-posing-as-vpns) (`kaspersky-vpn-surge-2024`).
- [HIBP о SplitVPN](https://haveibeenpwned.com/Breach/SplitVPN) (`hibp-splitvpn`), [Bitdefender о SplitVPN](https://www.bitdefender.com/en-us/blog/hotforsecurity/splitvpn-breach-58-million-connection-logs) (`bitdefender-splitvpn-2026`).
- [FTC: окончательное решение по Avast](https://www.ftc.gov/news-events/news/press-releases/2024/06/ftc-finalizes-order-avast-banning-it-selling-or-licensing-web-browsing-data-advertising-requiring-it) (`ftc-avast-2024`).

_Проверено 25.12.2026._
