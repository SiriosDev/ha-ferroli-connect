<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</p>

# Ferroli Connect dla Home Assistant

[🇬🇧English](README.md) | [🇪🇦Español](README.es.md) | [🇮🇹Italiano](README.it.md) | [🇬🇷Ελληνικά](README.el.md) | 🇵🇱Polski | [🇷🇴Română](README.ro.md)

<p align="center">Połącz kocioł i termostaty Ferroli Connect z Home Assistant: sprawdzaj temperatury i stan urządzeń, ustawiaj temperatury zadane i opcjonalnie wysyłaj tygodniowe harmonogramy.</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?label=release" alt="Najnowsze wydanie">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="Licencja MIT">
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.10-blue" alt="Testowano z Home Assistant 2026.10">
</p>

> **Nieoficjalna integracja społeczności.** Projekt nie jest tworzony,
> zatwierdzony, wspierany ani rekomendowany przez Ferroli i nie jest z tą
> firmą powiązany. Ferroli oraz wszystkie pozostałe nazwy produktów, logotypy
> i znaki towarowe należą do ich właścicieli. Zgodność zależy od urządzeń i
> danych dostępnych przez Ferroli Connect.

## Co możesz zrobić

Połącz konto Ferroli Connect z Home Assistant, aby w jednym miejscu
sprawdzać informacje o kotle i termostatach:

- sprawdzaj temperaturę w pomieszczeniu i stan termostatu;
- przeglądaj temperatury wody grzewczej i ciepłej wody użytkowej, aktywność
  oraz stan błędu kotła;
- reguluj temperatury zadane termostatu i kotła po włączeniu ich sterowania;
- przeglądaj i edytuj tygodniowe harmonogramy za pomocą dedykowanego panelu
  i karty dashboardu.

Odczyty mają charakter informacyjny, a dostępne funkcje zależą od danych
udostępnianych przez system i usługę chmurową. Sterowanie przekaźnikiem kotła
nie jest dostępne.

## Instalacja

Potrzebujesz Home Assistant i konta Ferroli Connect z co najmniej jednym
urządzeniem widocznym w aplikacji. Home Assistant musi mieć dostęp do usług
Ferroli Connect. Integrację testowano z Home Assistant Core 2026.10.x; nie
określono jeszcze minimalnej wersji.

### 1. Instalacja z Marketplace

1. Otwórz **Marketplace** w Home Assistant.
2. Wyszukaj **Ferroli Connect**.
3. Otwórz stronę integracji i wybierz **Zainstaluj**.
4. Wykonaj wyświetlone instrukcje, aby dokończyć instalację lub ponownie
   uruchomić Home Assistant.

Jeśli integracji nie ma, dodaj
`https://github.com/netcraker01/ha-ferroli-connect` w
**HACS → Dodaj z linku**.
Następnie pobierz Ferroli Connect i, jeśli to konieczne, uruchom ponownie Home
Assistant.

### 2. Instalacja przez HACS (2026.11 i wcześniejsze)

Jeśli Ferroli Connect nie jest dostępny w Marketplace, możesz użyć HACS:

1. Otwórz **HACS → Integracje → Eksploruj i pobierz**.
2. Wyszukaj **Ferroli Connect**, otwórz stronę integracji i wybierz
   **Pobierz**.
3. Uruchom ponownie Home Assistant.

Jeśli integracji nie ma w HACS, dodaj
`https://github.com/netcraker01/ha-ferroli-connect` w
**HACS → ⋮ → Repozytoria niestandardowe**, wybierając kategorię
**Integracja**. Następnie pobierz Ferroli Connect i uruchom ponownie Home
Assistant.

### 3. Instalacja ręczna

1. Pobierz najnowsze wydanie ze strony
   [GitHub Releases](https://github.com/netcraker01/ha-ferroli-connect/releases/latest).
2. W katalogu konfiguracji Home Assistant (tam, gdzie znajduje się
   `configuration.yaml`), utwórz `custom_components`, jeśli jeszcze go nie ma.
3. Skopiuj folder `custom_components/ferroli_connect` z pobranych plików do
   tego katalogu. Końcowa ścieżka powinna wyglądać tak:
   `custom_components/ferroli_connect/manifest.json`.
4. Uruchom ponownie Home Assistant.

Aby zaktualizować instalację ręczną, zastąp folder integracji folderem z
nowszego wydania i ponownie uruchom Home Assistant.

## Konfiguracja

1. Przejdź do **Ustawienia → Urządzenia i usługi → Dodaj integrację**.
2. Wyszukaj **Ferroli Connect** i podaj nazwę użytkownika oraz hasło do konta.
3. Wybierz urządzenie, które chcesz dodać.
4. Opcjonalnie wybierz model kotła, aby wyświetlać informacje o kodach błędów.

Hasło służy do logowania i nie jest przechowywane. Home Assistant zapisuje
nazwę użytkownika i token dostępu, aby utrzymać połączenie. Chroń konfigurację
Home Assistant i kopie zapasowe.

Jeśli token wygaśnie, Home Assistant poprosi o ponowne zalogowanie. Podaj
poświadczenia Ferroli Connect, aby odnowić połączenie.

## Funkcje

### Monitorowanie

Bez włączania sterowania Home Assistant może wyświetlać temperaturę i stan
termostatu, temperatury wody grzewczej i ciepłej wody użytkowej, aktywność
ogrzewania i palnika, ciśnienie wody, modulację ogrzewania oraz tryb
Lato/Zima, jeśli zgłasza go urządzenie. Dostępność niektórych odczytów i
encji diagnostycznych zależy od danych modelu.

### Katalogi kodów błędów kotła

Opcjonalne katalogi są dostępne dla modeli:

- [BLUEHELIX HITECH RRT C](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.pdf)
- [BLUEHELIX ALPHA C](custom_components/ferroli_connect/error_codes/bluehelix_alpha_c.pdf)
- [BLUEHELIX HITECH RRT K 50](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_k_50.pdf)
- [BLUEHELIX THETA 24 C](custom_components/ferroli_connect/error_codes/bluehelix_theta_24_c.pdf)

Opisy mają charakter informacyjny i nie stanowią diagnozy. Zawsze korzystaj z
oficjalnej instrukcji kotła i skonsultuj się z wykwalifikowanym serwisantem.
Potwierdzenie naprawy w Home Assistant zamyka powiadomienie, ale nie wysyła
polecenia do kotła ani nie sprawdza, czy usterka została usunięta.

<details>
<summary>Współtwórz katalog kodów błędów</summary>

Masz model kotła, którego nie ma na liście? Pomóż rozszerzyć katalogi,
przygotowując plik JSON zgodny ze strukturą
[istniejącego katalogu](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.json),
z przetłumaczonymi sekcjami `definitions`, `extras` i `codes`. Otwórz pull
request z katalogiem i dodaj model w pliku
[`const.py`](custom_components/ferroli_connect/const.py); jeśli potrzebujesz
pomocy, otwórz [issue](https://github.com/netcraker01/ha-ferroli-connect/issues).
</details>

## Sterowanie wymaga Twojej wyraźnej zgody

Dodanie integracji włącza tylko odczyty. **Sterowanie nie jest automatycznie
autoryzowane.** Podczas konfiguracji urządzenia zaznacz osobno każdą
wybraną opcję albo włącz ją później w
**Ustawienia → Urządzenia i usługi → Ferroli Connect → Konfiguruj**. Te trzy
zgody są niezależne:

- **„Rozumiem, włącz sterowanie termostatem”** — dodaje sterowanie
  temperaturą i trybem termostatu pokojowego. Home Assistant czeka na
  aktualny odczyt zgodny z poleceniem.
- **„Rozumiem, włącz sterowanie temperaturami zadanymi kotła”** — dodaje
  sterowanie temperaturą zadaną wody grzewczej i ciepłej wody użytkowej.
  Home Assistant czeka na potwierdzenie w telemetrii.
- **„Rozumiem, włącz wysyłanie programu i temperatur T1 / T2 / T3”** —
  dodaje temperatury poziomów programu, edytor harmonogramu i wysyłanie
  programu. Wynik wysyłania to **wysłano**; nie potwierdza to zapisu ani
  zastosowania programu w termostacie.

Jeśli nie zaznaczysz opcji, odpowiadające jej elementy sterujące nie zostaną
utworzone. Ustawienia możesz zmienić później w **Konfiguruj**; po zapisaniu
Home Assistant ponownie załaduje integrację.

Sterowanie termostatem obsługuje tryby **Heat/Off** oraz ustawienia
**Ręczny**, **Wakacje** i **Programowanie**. Niektóre zmiany wymagają, aby
termostat zgłaszał znany stan i zapisaną ręczną temperaturę zadaną.

Obsługiwane zakresy:

- woda grzewcza: **25–85 °C**, co 1 °C;
- ciepła woda użytkowa: **30–65 °C**, co 1 °C;
- temperatura zadana w pomieszczeniu: **5–35 °C**, co 0,5 °C;
- temperatury programu T1/T2/T3: **5–35 °C**, co 0,5 °C.

## Harmonogram tygodniowy

Włącz **„Rozumiem, włącz wysyłanie programu i temperatur T1 / T2 / T3”** w
opcjach integracji. Następnie otwórz panel programu z paska bocznego albo
dodaj kartę do dashboardu. Karta ma **edytor wizualny** z opcjonalnym tytułem
i selektorem encji czujnika harmonogramu. Możesz też skonfigurować ją w YAML:

```yaml
type: custom:ferroli-weekly-schedule
title: Harmonogram ogrzewania # opcjonalnie
entity: sensor.thermostat_program_temperature # opcjonalnie; dostępne również w edytorze wizualnym
# device_id: "0123ABCD" # zgodność ze starszymi kartami; w nowych użyj entity
```

`type` jest wymagane. `title` zmienia nagłówek karty. `entity` wybiera
czujnik zaprogramowanej temperatury termostatu; po jego ustawieniu selektor
termostatu wewnątrz karty jest ukryty. Oba pola opcjonalne są dostępne w
edytorze wizualnym. Istniejące dashboardy mogą nadal używać starszego pola
`device_id`.

Wybierz termostat i dzień, odśwież jego odczyty i edytuj półgodzinne
przedziały. Dostępne poziomy to **T1 – Ochrona przed mrozem**,
**T2 – Ekonomiczny** i **T3 – Komfortowy**.

Integracja odczytuje programy i temperatury T1/T2/T3 podczas okresowego
odpytywania. Pokazywane są tylko dni zwrócone przez termostat; do wysłania
pełnego tygodnia potrzebne są wszystkie siedem dni. Jeśli nie ma jeszcze
dostępnego programu, edytor tworzy wersję roboczą z T2/Ekonomicznym we
wszystkich przedziałach; **nie zostanie wysłana, dopóki jej nie zatwierdzisz**.

Pomyślne wysłanie potwierdza tylko publikację komunikatu, a nie zapisanie lub
zastosowanie zmiany przez termostat. Wyświetlana wysłana wartość jest
oznaczana jako **wysłana / niepotwierdzona**. Lokalne wskaźniki wysłania
znikają po ponownym załadowaniu integracji; odpytywanie nadal dostarcza odczyty
urządzenia.

## Prywatność i ograniczenia

- Integracja komunikuje się z usługami chmurowymi Ferroli Connect; nie trzeba
  konfigurować lokalnego brokera MQTT.
- Ta integracja łączy się z tymi samymi serwerami co aplikacja Ferroli
  Connect. Podobnie jak aplikacja, jej działanie zależy bezpośrednio od
  połączenia internetowego z tymi usługami. Jeśli masz wiedzę techniczną i
  sprzęt do wykonania przekierowania DNS, możesz użyć tej lokalnej alternatywy:

  [![Repozytorium GitHub lokalnej alternatywy](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)
  [![Bezpośredni link lokalnej alternatywy w Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- Hasło nie jest przechowywane, ale token dostępu tak. Chroń pliki i kopie
  zapasowe Home Assistant.
- To projekt społecznościowy; nie zweryfikowano wszystkich kombinacji kotła,
  termostatu i oprogramowania sprzętowego.
- Harmonogramy i temperatury T1/T2/T3 są odczytywane przez odpytywanie, ale
  samo wysłanie zmiany nie potwierdza jej zapisania przez urządzenie.
- Sterowanie przekaźnikiem kotła i przeglądanie historii alarmów nie są
  dostępne.
- Tłumaczenia interfejsu Home Assistant są dostępne po angielsku, hiszpańsku,
  włosku, grecku, polsku i rumuńsku.

Szczegóły usług, ograniczenia protokołu i instrukcje testowania opisano w
[dokumentacji technicznej](docs/TECHNICAL.md) (po angielsku).

## Rozwiązywanie problemów

- **Nieprawidłowe dane logowania:** sprawdź nazwę użytkownika i hasło Ferroli
  Connect, a następnie spróbuj ponownie. Jeśli integracja jest już
  skonfigurowana, dokończ ponowne uwierzytelnianie w Home Assistant.
- **Nie znaleziono urządzeń:** upewnij się, że konto ma zarejestrowane
  urządzenie widoczne w aplikacji Ferroli Connect.
- **Encje są niedostępne:** sprawdź połączenie internetowe Home Assistant i
  dostępność urządzenia przez Ferroli Connect. Dostępność encji zależy od
  danych zwracanych przez urządzenie.
- **Polecenie zostało odrzucone:** sprawdź, czy odpowiednia opcja sterowania
  jest włączona. Termostat może też wymagać znanego stanu i zapisanej ręcznej
  temperatury zadanej.
- **Niekompletny harmonogram:** odśwież odczyty termostatu. Brakujące dni nie
  są uzupełniane automatycznie; do wysłania tygodnia potrzebne są wszystkie
  siedem.

Aby zgłosić problem, utwórz
[zgłoszenie w GitHub](https://github.com/netcraker01/ha-ferroli-connect/issues)
i podaj model kotła oraz wersje Home Assistant i integracji. Przed
udostępnieniem logów usuń z nich hasła, tokeny i dane logowania.

## Licencja i znaki towarowe

Projekt jest udostępniany na warunkach [licencji MIT](LICENSE). Ferroli oraz
wszystkie pozostałe nazwy produktów, logotypy i znaki towarowe należą do ich
właścicieli.
