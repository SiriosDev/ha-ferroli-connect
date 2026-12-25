<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</div>
<br>
<div align="center">

[![Najnowsze wydanie](https://img.shields.io/github/v/release/SiriosDev/ha-ferroli-connect?label=release&style=for-the-badge)][RELEASE_URL]
[![Licencja](https://img.shields.io/github/license/SiriosDev/ha-ferroli-connect?style=for-the-badge)][LICENSE_URL]
[![Zgodność z Home Assistant 2026.12](https://img.shields.io/badge/Home%20Assistant-2026.12-blue?style=for-the-badge)][HA_URL]

[![Release Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/release-source.yml?style=for-the-badge&label=Release)][RELEASE_WF_URL]
[![HACS Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/hacs.yml?style=for-the-badge&label=HACS)][HACS_WF_URL]
[![Hassfest Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/hassfest.yml?style=for-the-badge&label=Hassfest)][HASSFEST_WF_URL]
[![Error Catalogue Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/validate-error-catalogues.yml?style=for-the-badge&label=Catalogues)][ERROR_WF_URL]

</div>

[HA_URL]: https://home-assistant.io/
[LICENSE_URL]: https://github.com/SiriosDev/ha-ferroli-connect/blob/main/LICENSE
[RELEASE_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/release.yml
[RELEASE_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/release-source.yml
[HACS_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/hacs.yml
[HASSFEST_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/hassfest.yml
[ERROR_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/validate-error-catalogues.yml

# Ferroli Connect dla Home Assistant

[🇬🇧English](README.md) | [🇪🇦Español](README.es.md) | [🇮🇹Italiano](README.it.md) | [🇫🇷Français](README.fr.md) | [🇬🇷Ελληνικά](README.el.md) | 🇵🇱Polski | [🇷🇴Română](README.ro.md)

> Szczególne podziękowania dla [@netcraker01](https://github.com/netcraker01) za stworzenie pierwotnej integracji i położenie fundamentów pod ten projekt.

**Połącz kocioł i termostaty Ferroli Connect z Home Assistant: sprawdzaj temperatury i stany, zarządzaj temperaturami zadanymi i opcjonalnie wysyłaj tygodniowe harmonogramy.**

## Co możesz zrobić

Połącz konto Ferroli Connect z Home Assistant, aby w jednym miejscu
sprawdzać informacje o kotle i termostatach:

- monitoruj i edytuj temperatury pomieszczenia i wody albo stan termostatu;
  - w tym aktywność i modulację palnika oraz kody błędów z opisami;
- przeglądaj i edytuj harmonogramy tygodniowe za pomocą dedykowanego panelu
  lub karty dashboardu.

> [!TIP]
>
> Podane wartości mają charakter wyłącznie orientacyjny; należy zawsze kierować
> się rzeczywistymi parametrami sprzętu oraz instrukcjami producenta.
> Dostępne funkcje mogą się różnić w zależności od danych dostarczonych
> przez producenta kotła.

## Instalacja

Potrzebujesz Home Assistant i konta Ferroli Connect z co najmniej jednym
urządzeniem widocznym w aplikacji. Home Assistant musi mieć dostęp do usług
Ferroli Connect. Integrację testowano z Home Assistant Core 2026.10.x; obecnie
nie określono minimalnej wersji.

### 1. Instalacja z Marketplace

1. Otwórz **Marketplace** w Home Assistant.
2. Wyszukaj **Ferroli Connect**.
3. Otwórz stronę integracji i wybierz **Zainstaluj**.
4. Postępuj zgodnie z instrukcjami, aby dokończyć konfigurację lub ponownie uruchomić Home Assistant.

Jeśli integracji nie ma na liście, dodaj
`https://github.com/SiriosDev/ha-ferroli-connect` w
**Marketplace → Dodaj z linku**.
Następnie pobierz Ferroli Connect i, jeśli to konieczne, uruchom ponownie Home
Assistant.

### 2. Instalacja przez HACS (2026.11 i wcześniejsze)

Jeśli Ferroli Connect nie jest dostępny w Marketplace, możesz użyć HACS:

1. Otwórz **HACS → Integracje → Eksploruj i pobierz**.
2. Wyszukaj **Ferroli Connect**, otwórz stronę integracji i wybierz **Pobierz**.
3. Uruchom ponownie Home Assistant.

Jeśli integracji nie ma na liście, dodaj
`https://github.com/SiriosDev/ha-ferroli-connect` w
**HACS → ⋮ → Repozytoria niestandardowe**, wybierając kategorię
**Integracja**. Następnie pobierz Ferroli Connect i ponownie uruchom Home
Assistant.

### 3. Instalacja ręczna

1. Pobierz najnowsze wydanie ze strony
   [GitHub Releases](https://github.com/SiriosDev/ha-ferroli-connect/releases/latest).
2. W katalogu konfiguracji Home Assistant (w którym znajduje się
   `configuration.yaml`) utwórz `custom_components`, jeśli jeszcze go nie ma.
3. Skopiuj folder `custom_components/ferroli_connect` z pobranych plików do
   tego katalogu. Końcowa ścieżka musi być następująca:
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

Integracja tworzy encje monitorujące na podstawie danych zgłaszanych przez
bramkę, kocioł i termostaty. Niektóre odczyty zależą od modelu lub są
dostępne tylko wtedy, gdy urządzenie zgłasza prawidłową wartość.

| Encja                              | Raportowane informacje                                                                                                                                                     | Zależna od urządzenia |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- |
| Termostat pokojowy                 | Bieżąca i docelowa temperatura pomieszczenia oraz stany: `Off` (przez `State` encji **Climate**) i `Manual`, `Vacation` lub `Schedule` (przez `Preset` encji **Climate**). | ❌                    |
| Temperatura pomieszczenia          | Bieżąca temperatura zgłaszana przez każdy termostat.                                                                                                                       | ❌                    |
| Temperatura wody grzewczej         | Bieżąca temperatura wody grzewczej.                                                                                                                                        | ❌                    |
| Temperatura ciepłej wody użytkowej | Bieżąca temperatura ciepłej wody użytkowej.                                                                                                                                | ❌                    |
| Aktywność palnika                  | Informacja, czy palnik jest włączony.                                                                                                                                      | ❌                    |
| Modulacja palnika                  | Modulacja palnika w procentach.                                                                                                                                            | ✔️                    |
| Aktywność wody grzewczej           | Informacja, czy aktywność wody grzewczej jest włączona.                                                                                                                    | ✔️                    |
| Aktywność ciepłej wody użytkowej   | Informacja, czy aktywność ciepłej wody użytkowej jest włączona.                                                                                                            | ✔️                    |
| Ciśnienie wody                     | Ciśnienie w barach, jeśli jest zgłaszane. (Domyślnie wyłączone.)                                                                                                           | ✔️                    |
| Błąd kotła                         | Wskaźnik błędu z kodem oraz, jeśli dostępne, krótkim opisem nieprawidłowości, przyczyny i możliwego rozwiązania. [⚠️](#informacje-o-błędach-kotła)                         | ✔️                    |
| Tryb zima/lato                     | Lato, Zima lub Off (tylko jeśli urządzenie obsługuje tę funkcję).                                                                                                          | ✔️                    |
| Diagnostyka urządzenia             | Identyfikatory, wersje, sygnał i inne dostępne metadane bramki, kotła i termostatu. (Domyślnie wyłączone.)                                                                 | ✔️                    |

### Sterowanie

> [!WARNING]
>
> Elementy sterujące są tworzone tylko po włączeniu odpowiedniej zgody podczas
> konfiguracji lub w opcjach integracji. Zobacz
> [Sterowanie wymaga Twojej wyraźnej zgody](#sterowanie-wymaga-twojej-wyraźnej-zgody),
> aby poznać uprawnienia i obsługiwane zakresy.

| Sterowanie                                | Możliwości                                                                                                                 |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Termostat pokojowy                        | Ustawia temperaturę docelową i tryb: Off (**Mode** encji Climate), Manual, Vacation i Schedule (**Preset** encji Climate). |
| Temperatura zadana wody grzewczej         | Ustawia temperaturę zadaną wody grzewczej kotła w zakresie 25–85 °C, co 1 °C.                                              |
| Temperatura zadana ciepłej wody użytkowej | Ustawia temperaturę zadaną CWU kotła w zakresie 30–65 °C, co 1 °C.                                                         |
| Harmonogram tygodniowy                    | Edytuje i wysyła harmonogramy termostatu za pomocą panelu, karty dashboardu lub opisanych niżej akcji.                     |
| Temperatury programu/stref grzewczych     | Ustawia temperatury Frost, Economy i Comfort w zakresie 5–35 °C, co 0,5 °C.                                                |

Wewnętrzny przekaźnik kotła nie jest dostępny do bezpośredniego sterowania
przez Connect™. Ta funkcja sterowania nie jest udostępniana.

W zależności od sposobu obsługi polecenia przez bramkę może ono zostać
dostarczone, ale nie zastosowane. W przypadku ważnych zmian, takich jak
harmonogramy lub temperatury wody, sprawdź wynik po następnym odpytywaniu lub
ponownie załaduj integrację. W przypadku harmonogramów możesz także użyć
przycisku odświeżania na karcie lub w panelu.

#### Harmonogram tygodniowy

| Szczegóły harmonogramu | Działanie                                                                                           |
| ---------------------- | --------------------------------------------------------------------------------------------------- |
| Tydzień i przedziały   | Siedem dni, począwszy od niedzieli, po 48 półgodzinnych przedziałów dziennie.                       |
| Temperatury programu   | `1` = T1/Frost, `2` = T2/Economy, `3` = T3/Comfort. Temperatury trzech poziomów ustawia się osobno. |
| Wysyłanie              | Wysłanie całego tygodnia wymaga danych dla wszystkich siedmiu dni.                                  |

##### Karta i panel

Po włączeniu wysyłania harmonogramu otwórz **Connect Schedule** na pasku
bocznym Home Assistant albo dodaj niestandardową kartę do dashboardu. Karta
może być powiązana z konkretnym termostatem.

```yaml
type: custom:ferroli-weekly-schedule
title: Heating schedule # optional
entity: sensor.thermostat_program_temperature # optional; select in the visual editor
show_temperatures: false # optional; defaults to true
show_title: false # optional; defaults to true
# device_id: "0123ABCD" # legacy fallback for existing dashboards; prefer entity
```

| Opcja YAML                         | Wymagana | Opis                                                                                                                                                          |
| ---------------------------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `type`                             | Tak      | Musi mieć wartość `custom:ferroli-weekly-schedule`.                                                                                                           |
| `title`                            | Nie      | Zmienia nagłówek karty.                                                                                                                                       |
| `show_title`                       | Nie      | Wyświetla tytuł karty. Domyślnie `true`; ta opcja nie wpływa na pasek tytułu panelu.                                                                          |
| `entity`                           | Nie      | Wybiera encję czujnika zaprogramowanej temperatury termostatu. Po ustawieniu ukrywa selektor termostatu w karcie; można ją także wybrać w edytorze wizualnym. |
| `device_id`                        | Nie      | Starsza opcja dla istniejących dashboardów. W nowych kartach zalecane jest `entity`.                                                                          |
| `show_temperatures`                | Nie      | Wyświetla elementy sterujące temperaturą T1/T2/T3 obok wyboru dnia. Domyślna wartość to `true`.                                                               |
| `show_active_slot`                 | Nie      | Wyróżnia aktywny przedział półgodzinny. Domyślnie `true`; można wyłączyć tę opcję w edytorze wizualnym lub ustawić na `false`.                                |
| `t1_color`, `t2_color`, `t3_color` | Nie      | Zmieniają kolory T1, T2 i T3. Każdy kolor należy podać jako listę RGB (np. `[52, 152, 219]`); przy braku ustawienia używane są kolory motywu Home Assistant.  |
| `active_slot_color`                | Nie      | Ustawia kolor wyróżnienia aktywnego przedziału jako listę RGB (np. `[46, 125, 50]`). Jeśli nie podano wartości, używany jest kolor motywu Home Assistant.     |

| Funkcja karty/panelu   | Działanie                                                                                                                                        |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Wybór termostatu       | Wybierz termostat za pomocą jego encji harmonogramu; selektor ukrywa się automatycznie, gdy w konfiguracji karty wybrano jeden termostat.        |
| Wybór dnia             | Wybierz dzień tygodnia od niedzieli do soboty; domyślnie wyświetlany jest bieżący dzień.                                                         |
| Ustawienia temperatury | Ustaw T1/Frost, T2/Economy i T3/Comfort obok wyboru dnia. Karta może je ukryć przez `show_temperatures: false`; panel zawsze je pokazuje.        |
| Edytor wizualny        | Pozwala skonfigurować wyróżnienie aktywnej godziny oraz kolory T1/T2/T3 i wyróżnienia.                                                           |
| Pasek panelu           | Wyświetla tytuł panelu i przycisk powrotu; przycisk odświeżania pozostaje po prawej stronie.                                                     |
| Odśwież                | Odświeża dane harmonogramu.                                                                                                                      |
| Edycja harmonogramu    | Zmieniaj półgodzinne przedziały za pomocą **T1 – Frost**, **T2 – Economy** lub **T3 – Comfort**. Przeciągaj i klikaj strefy, aby je modyfikować. |
| Edycja temperatury     | Zmieniaj temperaturę dla **T1 – Frost**, **T2 – Economy** lub **T3 – Comfort**.                                                                  |

##### Akcje

Usługi obsługujące odpowiedź są dostępne po włączeniu wysyłania harmonogramu.
Wybierz urządzenie termostatu w Home Assistant; wartości harmonogramu to `1`
dla T1, `2` dla T2 i `3` dla T3.

| Usługa                              | Pola i działanie                                                                                                                      |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `ferroli_connect.set_schedule`      | Wymaga list dla wszystkich siedmiu dni, każdej zawierającej dokładnie 48 wartości (`1`, `2` lub `3`). Wysyła cały harmonogram.        |
| `ferroli_connect.set_schedule_slot` | Wymaga dnia, początkowego indeksu przedziału (`0`–`47`) i wartości (`1`–`3`). Opcjonalny końcowy indeks włącznie zmienia cały zakres. |
| `ferroli_connect.read_schedule`     | Odczytuje wybrany dzień lub cały tydzień. Opcjonalny limit czasu wynosi 1–120 sekund (domyślnie 10).                                  |

##### `ferroli_connect.set_schedule`

| Pole                | Wymagane | Opis                                                                                                                                                                                               |
| ------------------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Urządzenie docelowe | Tak      | Wybierz urządzenie termostatu w Home Assistant.                                                                                                                                                    |
| `sunday`–`saturday` | Tak      | Podaj listy dla wszystkich siedmiu dni. Każda musi zawierać dokładnie 48 półgodzinnych wartości: `1` dla T1/Frost, `2` dla T2/Economy lub `3` dla T3/Comfort, w kolejności od niedzieli do soboty. |

Przykład:

```yaml
service: ferroli_connect.set_schedule
target:
  device_id: "0123ABCD"
data:
  sunday:
    - 1 # 00:00–00:30
    - 2 # 00:30–01:00
    - 3 # 01:00–01:30
    # ... 45 more values ...
  monday: # Same as sunday
  tuesday: # Same as sunday
  wednesday: # Same as sunday
  thursday: # Same as sunday
  friday: # Same as sunday
  saturday: # Same as sunday
```

##### `ferroli_connect.set_schedule_slot`

| Pole                | Wymagane | Opis                                                                                              |
| ------------------- | -------- | ------------------------------------------------------------------------------------------------- |
| Urządzenie docelowe | Tak      | Wybierz urządzenie termostatu w Home Assistant.                                                   |
| `day`               | Tak      | Zmieniany dzień: `sunday`, `monday`, `tuesday`, `wednesday`, `thursday`, `friday` lub `saturday`. |
| `start_time`        | Tak      | Indeks półgodzinnego przedziału od `0` do `47`; na przykład `13` oznacza 06:30.                   |
| `end_time`          | Nie      | Opcjonalny końcowy indeks włącznie od `0` do `47`.                                                |
| `value`             | Tak      | Poziom temperatury: `1` dla T1/Frost, `2` dla T2/Economy lub `3` dla T3/Comfort.                  |

Przykład:

```yaml
service: ferroli_connect.set_schedule_slot
target:
  device_id: "0123ABCD"
data:
  day: monday
  start_time: 13
  end_time: 16 # optional, inclusive; omit to change only slot 13
  value: 2
```

Usługa używa prawidłowego, znanego harmonogramu dla tego dnia. Jeśli nie ma
dostępnej wartości bazowej, odczytuje dzień przed zmianą wskazanego przedziału.

### Informacje o błędach kotła

Katalogi kodów błędów są opcjonalne. W formularzu konfiguracji selektor
pokazuje dostępne kotły jako `<producent> - <nazwa kotła>`.

<details>
<summary>Ferroli</summary>

- [Bluehelix Hitech Rrt C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json)
- ⚠️⚠️ **Nieprzetestowane na rzeczywistych kotłach, ale powinno działać** ⚠️⚠️
- [Atlas D](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d.json)
- [Atlas D Eco 30 42 K 100 130 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_30_42_k_100_130_unit.json)
- [Atlas D Eco 56 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_56_unit.json)
- [Atlas D Eco Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_si_unit.json)
- [Atlas D Eco Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_unit.json)
- [Bluehelix Alpha C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_alpha_c.json)
- [Bluehelix Hitech B 34 K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_b_34_k_50.json)
- [Bluehelix Hitech Rrt H 2022](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_h_2022.json)
- [Bluehelix Hitech Rrt H 2025](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_h_2025.json)
- [Bluehelix Hitech Rrt K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_k_50.json)
- [Bluehelix Theta 24 C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_theta_24_c.json)
- [Divatech D Ln C](custom_components/ferroli_connect/error_codes/Ferroli/divatech_d_ln_c.json)
- [Silent D Eco 30 Cond K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_k_100_unit.json)
- [Silent D Eco 30 Cond Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_si_unit.json)
- [Silent D Eco 30 Cond Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_unit.json)
- [Silent D Eco 30 K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_k_100_unit.json)
- [Silent D Eco 30 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_si_unit.json)
- [Silent D Eco 30 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_unit.json)
- [Silent D Eco 40 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_40_si_unit.json)
- ⚠️⚠️ **Nieprzetestowane na rzeczywistych kotłach, może nie działać poprawnie** ⚠️⚠️
- [Force W](custom_components/ferroli_connect/error_codes/Ferroli/force_w.json)
- [Mach](custom_components/ferroli_connect/error_codes/Ferroli/mach.json)
- [Opera](custom_components/ferroli_connect/error_codes/Ferroli/opera.json)

</details>

> [!WARNING]
>
> Opisy mają charakter pomocniczy i nie stanowią diagnozy. Zawsze korzystaj
> z oficjalnych instrukcji kotła i bramki lub skonsultuj się z wykwalifikowanym
> technikiem. Potwierdzenie naprawy w Home Assistant zamyka tylko
> powiadomienie; nie wysyła polecenia do kotła ani nie sprawdza, czy usterka
> została usunięta.

<details>
<summary>Współtwórz katalog kodów błędów</summary>

Masz model kotła, którego nie ma na liście? Pomóż rozszerzyć katalogi,
przygotowując plik JSON zgodny ze strukturą
[istniejącego katalogu](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json),
w tym z głównym polem `name` i przetłumaczonymi sekcjami `definitions`,
`extras` i `codes`. Umieść go w folderze producenta; selektor automatycznie
wykryje katalog. Otwórz pull request z katalogiem; jeśli potrzebujesz pomocy,
otwórz [issue](https://github.com/SiriosDev/ha-ferroli-connect/issues).
Zapoznaj się z [przewodnikiem dla współtwórców](CONTRIBUTING.md), aby poznać
wymagania dotyczące struktury katalogu, źródeł i weryfikacji.

</details>

## Sterowanie wymaga Twojej wyraźnej zgody

Ze względu na charakter sterowania i jego możliwy wpływ na system, przed
użyciem wymagana jest wyraźna zgoda. Dodanie integracji włącza wyłącznie
odczyty. **Sterowanie nie jest autoryzowane automatycznie.** Podczas
konfiguracji urządzenia zaznacz każdą wybraną opcję albo włącz ją później w
**Ustawienia → Urządzenia i usługi → Ferroli Connect → Konfiguruj**. Trzy
zgody są niezależne:

- **„Rozumiem, włącz sterowanie termostatem”** — dodaje sterowanie
  temperaturą i trybem termostatu pokojowego.
- **„Rozumiem, włącz sterowanie temperaturami zadanymi kotła”** — dodaje
  sterowanie temperaturami zadanymi wody grzewczej i ciepłej wody użytkowej.
- **„Rozumiem, włącz wysyłanie harmonogramu i temperatur T1/T2/T3”** —
  dodaje sterowanie temperaturami poziomów harmonogramu, edytor i wysyłanie.

Jeśli opcja nie jest zaznaczona, odpowiadające jej elementy sterujące nie
zostaną utworzone. Możesz zmienić te ustawienia później w **Konfiguruj**.

Sterowanie termostatem obsługuje tryby **Heat/Off** oraz ustawienia
**Manual**, **Vacation** i **Schedule**.

Obsługiwane zakresy temperatur zadanych:

- woda grzewcza: **25–85 °C**, co 1 °C;
- ciepła woda użytkowa: **30–65 °C**, co 1 °C;
- temperatura zadana w pomieszczeniu: **5–35 °C**, co 0,5 °C;
- temperatury harmonogramu T1/T2/T3: **5–35 °C**, co 0,5 °C.

## Prywatność i ograniczenia

- Integracja komunikuje się z usługami chmurowymi Ferroli Connect; nie trzeba
  konfigurować lokalnego brokera MQTT.
- Integracja łączy się z tymi samymi serwerami co aplikacja Ferroli Connect.
  Podobnie jak aplikacja, zależy bezpośrednio od połączenia internetowego z
  tymi usługami. Jeśli masz wiedzę techniczną i sprzęt do przekierowania DNS,
  możesz skorzystać z tej lokalnej alternatywy:

  [![Repozytorium GitHub lokalnej alternatywy](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)

  [![Bezpośredni link do lokalnej alternatywy w Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- Hasło nie jest przechowywane, ale token dostępu jest. Chroń pliki i kopie
  zapasowe Home Assistant.
- To projekt społecznościowy; nie zweryfikowano wszystkich kombinacji kotła,
  termostatu i firmware.
- Sterowanie przekaźnikiem kotła i przeglądanie historii alarmów nie są
  dostępne.
- Tłumaczenia interfejsu Home Assistant są dostępne po angielsku, hiszpańsku,
  włosku, grecku, polsku i rumuńsku.

Informacje o usługach, ograniczeniach protokołu i testach znajdziesz w
[dokumentacji technicznej](docs/TECHNICAL.md) (w języku angielskim).

## Rozwiązywanie problemów

- **Nieprawidłowe dane logowania:** sprawdź nazwę użytkownika i hasło Ferroli
  Connect, a następnie spróbuj ponownie. Jeśli integracja jest już
  skonfigurowana, dokończ ponowne uwierzytelnianie w Home Assistant.
- **Nie znaleziono urządzeń:** upewnij się, że konto ma zarejestrowane
  urządzenie widoczne w aplikacji Ferroli Connect.
- **Encje są niedostępne:** sprawdź połączenie internetowe Home Assistant i
  dostępność urządzenia za pośrednictwem Ferroli Connect. Dostępność może
  zależeć od danych zgłaszanych przez urządzenie.
- **Polecenie zostało odrzucone:** sprawdź, czy odpowiednia opcja sterowania
  jest włączona.

Aby zgłosić problem, utwórz
[zgłoszenie w GitHub](https://github.com/SiriosDev/ha-ferroli-connect/issues)
i podaj model kotła oraz wersje Home Assistant i integracji. Przed
udostępnieniem logów usuń z nich hasła, tokeny i dane logowania. Wybierz
odpowiedni formularz issue, a przed utworzeniem pull requesta zapoznaj się
z [przewodnikiem dla współtwórców](CONTRIBUTING.md).

## Wykorzystanie AI

Etap inżynierii wstecznej tej integracji przeprowadzono w całości przy
wsparciu AI i bez dedykowanego nadzoru człowieka. AI wykorzystano również do
wyszukiwania źródeł i dokumentacji, przygotowywania komunikatów commitów oraz
wspomagania pisania kodu podczas prac programistycznych. Ustalenia dotyczące
protokołu mogą być niekompletne lub zależne od urządzenia; niezweryfikowane
działanie należy traktować ostrożnie, w miarę możliwości sprawdzać na
zgodnym sprzęcie i zgłaszać rozbieżności w issue.

## Licencja i znaki towarowe

Ferroli Connect Cloud jest udostępniany na warunkach [licencji MIT](LICENSE).

## Zastrzeżenie

Ferroli, Ferroli Connect, Topband i MXCHIP są znakami towarowymi lub zarejestrowanymi znakami towarowymi ich właścicieli.

Ferroli Connect Cloud to niezależny, społecznościowy projekt open source. Nie jest powiązany, zatwierdzony, sponsorowany ani oficjalnie związany z Ferroli, Topband, MXCHIP ani żadną z ich spółek zależnych.

Wszystkie znaki towarowe, logotypy, nazwy produktów i marek wymienione w tym projekcie stanowią własność odpowiednich właścicieli i są wykorzystywane wyłącznie w celach identyfikacyjnych i związanych ze zgodnością.

Użycie tych znaków towarowych nie oznacza partnerstwa, poparcia ani upoważnienia ze strony ich właścicieli.

Współtwórcy i opiekunowie projektu nie ponoszą odpowiedzialności za problemy, szkody ani zobowiązania wobec osób i rzeczy, które mogą wyniknąć z używania tej integracji. Użytkownikom zaleca się ostrożność oraz przestrzeganie oficjalnej dokumentacji i wytycznych Ferroli, profesjonalnych techników i innych właściwych podmiotów podczas korzystania z integracji.
