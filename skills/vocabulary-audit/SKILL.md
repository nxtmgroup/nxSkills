---
name: vocabulary-audit
description: Weryfikuje i ujednolica słownictwo w kodzie lub dokumentach wg uznanego słownika języka. Użyj przy przeglądzie tekstów aplikacji, procedur albo spornych par słów.
---

# vocabulary-audit

Gdy to samo słowo oznacza w projekcie dwie różne rzeczy (np. *Anuluj* raz zamyka okno bez zmian, a raz nieodwracalnie odwołuje zamówienie) albo dwie różne nazwy opisują to samo działanie (*Porzuć*, *Odrzuć*, *Usuń*), użytkownicy i pracownicy zaczynają się mylić. Ten skill porządkuje słownictwo: każde słowo ogólne dostaje **jedno precyzyjne znaczenie**, zgodne z uznanym słownikiem danego języka i rzeczywistym skutkiem w aplikacji lub procesie firmy.

Skill działa tak samo dobrze w **projektach programistycznych** (interfejs użytkownika, pliki tłumaczeń, komunikaty serwera, dokumentacja) jak w **dokumentach biznesowych** (procedury, regulaminy, instrukcje obsługi, wzory umów).

**Co badamy, a co pomijamy:** badamy słowa języka ogólnego użyte w węższym znaczeniu (czasowniki na przyciskach i w procedurach, nazwy stanów, rodzaje komunikatów). Pomijamy czysto branżowe terminy i skróty (np. *faktura korygująca*, *SLA*, *FEFO*, *partia*) — słownik języka ogólnego ich nie rozstrzyga.

---

## Trzy wymiary uruchomienia

Na starcie ustal z polecenia użytkownika i plików projektu trzy rzeczy (nie pytaj o nie, jeśli wynikają z kontekstu):

1. **Tryb słów:**
   - **Punktowy** — użytkownik podaje konkretną parę, grupę słów lub pytanie (np. *„rozstrzygnij cancel vs discard”*, *„sprawdź stan i status”*).
   - **Przegląd** — wyciągasz kandydatów z badanego zakresu i dzielisz je na zbiory słów bliskoznacznych.
2. **Zakres materiału (`Target Scope`):**
   - **Cały projekt** (domyślnie),
   - **Wskazana warstwa** (np. *tylko frontend*, *komunikaty backendu*, *same procedury*, *tłumaczenia DE*),
   - **Moduł / temat przekrojowy** (np. *moduł płatności*, *obsługa reklamacji* — znajdź pliki tego tematu we wszystkich warstwach),
   - **Ścieżka lub bieżąca zmiana** (wskazany folder/plik albo nowe napisy w `git diff` bieżącej gałęzi).
   - **Ważne:** nawet gdy badasz wąski wycinek (np. sam moduł płatności), istniejący słownik pojęć projektu (`GLOSSARY.md`, `slownik-pojec.md`, `know-how/firma.md`) oraz przewodnik stylu/UI czytasz zawsze jako **nadrzędne normy (tylko do odczytu)**, żeby nie stworzyć lokalnego dialektu sprzecznego z resztą firmy.
3. **Poziom dokładności (`effort`):**
   - **`quick`** (domyślny dla `git diff`, małego modułu i prostego pytania punktowego) — praca w jednym przebiegu bez subagentów; sprawdzenie zgodności ze słownikiem projektu i wyłapanie kolizji w zakresie; słownik zewnętrzny odpytywany tylko dla słów spornych.
   - **`standard`** (domyślny dla modułu, warstwy lub kilku grup słów) — wspólny indeks napisów; słownik zewnętrzny dla słów wieloznacznych i kolidujących; sprawdzenie logiki w kodzie/procedurze dla proponowanych zmian.
   - **`thorough`** (pełny audyt całego systemu lub dokumentacji przed wydaniem) — każde hasło weryfikowane w słowniku zewnętrznym i w logice działania, pełne scalenie raportów, niezależny przegląd każdej zmienionej gałęzi i pełny zestaw testów.
   - **`audit-only`** (modyfikator na żądanie użytkownika: *„tylko przeanalizuj / przygotuj decyzje”*) — zatrzymaj pracę po zapisaniu odpowiedzi w `decyzje.md`, bez edycji plików docelowych.

## Dopasowanie do narzędzia

- **Środowisko z terminalem i subagentami** *(Claude Code, Codex, Antigravity)*: buduj indeks skryptem `scripts/extract_strings.py`, a przy poziomie `standard`/`thorough` i ≥2 zbiorach rozdzielaj badanie zbiorów oraz wdrożenie w warstwach na równoległych subagentów.
- **Środowisko z Pythonem, bez subagentów** *(Claude Desktop/Web, ChatGPT z wgraną paczką `.zip`)*: używaj tych samych skryptów `scripts/extract_strings.py` i `scripts/merge_proposals.py`, a zbiory badaj po kolei.
- **Zwykły czat bez dostępu do plików**: prowadź analizę na wklejonych tekstach według tej samej metody i tabeli decyzji.

---

## Krok 0. Rekonesans, język i indeks napisów

1. **Sprawdź wznawianie pracy:** jeśli we wskazanym katalogu roboczym (domyślnie `.tmp/vocabulary-audit/` w repozytorium kodu lub `vocabulary_audit/` w folderze dokumentów, chyba że użytkownik wskazał inny) istnieją już pliki z poprzedniej sesji:
   - są raporty `zbior-*.md`, brak `decyzje.md` → przejdź od razu do **Kroku 3**;
   - jest `decyzje.md` bez sekcji `## Odpowiedzi` → przejdź do **Kroku 4**;
   - jest `decyzje.md` z wypełnionymi odpowiedziami → przejdź prosto do **Kroku 5**.
2. **Wykryj źródła i język:** zlokalizuj warstwy tekstów widocznych dla człowieka (interfejs `UI`, pliki tłumaczeń `I18N`, komunikaty serwera `SRV`, przewodnik stylu/UI `GUIDE`, dokumentację/procedury `DOCS`, słownik pojęć `GLOSS`). Sprawdź dominujący język napisów.
3. **Dobierz uznany słownik języka:** sięgnij do [`references/slowniki.md`](references/slowniki.md) po rekomendowany słownik główny, zapasowy oraz wskazówki morfologiczne dla wykrytego języka.
   - Jeśli język, zakres i słownik są jednoznaczne — **nie pytaj**, tylko poinformuj użytkownika jednym zdaniem (np. *„Badam moduł płatności po polsku wg SJP PWN (poziom standard).”*) i działaj dalej.
   - Zapytaj na starcie **tylko wtedy**, gdy występuje realna niejednoznaczność (np. projekt ma kilka języków tłumaczeń i nie wiadomo, który badać, brak oczywistego słownika dla rzadkiego języka albo nazwa modułu pasuje do kilku miejsc). Podaj wtedy zalecany słownik z `references/slowniki.md` jako pierwszą opcję.
4. **Zbuduj wspólny indeks napisów** (gdy masz dostęp do Pythona i plików) — raz na cały przebieg, aby nie skanować projektu wielokrotnie i od razu odsiać komentarze, docstringi, testy oraz pliki `.env`:
   ```bash
   python3 <ścieżka-skilla>/scripts/extract_strings.py index \
     --root <katalog-projektu> \
     --source UI=<ścieżka> --source SRV=<ścieżka> --source DOCS=<ścieżka> \
     [--include "<filtr-zakresu>"] [--git-diff <bazowa-gałąź>] \
     --out <katalog-roboczy>/corpus.jsonl
   ```

**Kryterium ukończenia Kroku 0:** znany jest język, wybrany słownik referencyjny, dokładna lista źródeł z prefiksami (`UI:`, `I18N:`, `SRV:`, `GUIDE:`, `DOCS:`, `GLOSS:`) oraz gotowy plik `corpus.jsonl` (lub tekst wejściowy w czacie).

---

## Krok 1. Dobór słów i podział na zbiory bliskoznaczne

*(W trybie **punktowym** pomiń ten krok — zbiór tworzą słowa podane przez użytkownika.)*

1. Wyciągnij kandydatów z indeksu (`python3 <ścieżka-skilla>/scripts/extract_strings.py candidates --index <katalog-roboczy>/corpus.jsonl`) oraz z istniejących list słów dozwolonych w projekcie (np. testy reguł przycisków):
   - czasowniki akcji (przyciski, pozycje menu, kroki procedur),
   - słowa otwierające powiadomienia o wyniku (np. *Zapisano…*, *Order archived*),
   - przymiotniki stanu (*aktywny / ważny / obowiązujący / roboczy*, *open / pending / suspended*),
   - ogólne rzeczowniki interfejsu i dokumentów (*stan / status*, *przyczyna / powód*, *błąd / odmowa / ostrzeżenie*, *komunikat / powiadomienie*).
2. Odfiltruj terminy ściśle branżowe.
3. Pogrupuj słowa w **rozłączne zbiory bliskoznaczne** (po ok. 10–18 słów, np. *1. Kończenie i odrzucanie*, *2. Zapis i zatwierdzanie*, *3. Tworzenie i zmiana*, *4. Dostępność i blokady*, *5. Widok, stany i komunikaty*). Kolizje znaczeniowe powstają wewnątrz grupy synonimów, więc słowa o pokrewnym znaczeniu muszą trafić do tego samego zbioru.
4. Zapisz tabelę zbiorów i wykaz źródeł w `<katalog-roboczy>/opis-przebiegu.md`.

**Kryterium ukończenia Kroku 1:** każde wybrane słowo należy do dokładnie jednego zbioru bliskoznacznego.

---

## Krok 2. Badanie słów

Przeczytaj [`references/brief-badanie.md`](references/brief-badanie.md) i wykonaj badanie dla każdego zbioru:
- przy ≥2 zbiorach i dostępnych subagentach uruchom po jednym subagencie na zbiór równolegle (każdy z własnym podkatalogiem `<katalog-roboczy>/cN/`, bez edycji plików projektu);
- w trybie punktowym, na poziomie `quick` albo bez subagentów wykonaj te same punkty bezpośrednio.

Kluczowe zasady badania (szczegóły i szablon raportu w `references/brief-badanie.md`):
1. Znaczenie bazowe z wybranego słownika (gdy strona słownika blokuje dostęp lub pokazuje bramkę CAPTCHA, nie obchodź jej — użyj słownika zapasowego z `references/slowniki.md`).
2. Wyszukanie wszystkich form wyrazu w `corpus.jsonl` zgodnie z morfologią języka.
3. Pogrupowanie użyć według rzeczywistego skutku: **co dzieje się z obiektem lub sprawą?** (znika bez śladu / zostaje w historii / przestaje obowiązywać / zmienia etap / znika tylko z ekranu). Przed zaproponowaniem zmiany przycisku lub komunikatu akcji **sprawdź w kodzie lub treści procedury**, co ta akcja faktycznie robi.
4. Jednozdaniowa definicja słowa w projekcie + werdykt dla każdej grupy (*zgodne* albo *odstające → proponowana fraza*, najlepiej słowo już obecne w słowniku projektu lub na sąsiednim ekranie).
5. Przy wielu zbiorach zapisz raport `zbior-N-<temat>.md` i zweryfikuj jego format:
   ```bash
   python3 <ścieżka-skilla>/scripts/merge_proposals.py --check <katalog-roboczy>/zbior-*.md
   ```

**Kryterium ukończenia Kroku 2:** wszystkie badane słowa mają definicję, werdykt i wykaz kolizji, a raporty przechodzą `--check` bez błędów.

---

## Krok 3. Scalenie wyników i hierarchia rozstrzygnięć

1. Przy wielu raportach **nie czytaj ich w całości** do kontekstu — scal same kolizje i tabele propozycji skryptem:
   ```bash
   python3 <ścieżka-skilla>/scripts/merge_proposals.py <katalog-roboczy>/zbior-*.md \
     --out <katalog-roboczy>/zmiany-zebrane.tsv \
     --collisions-out <katalog-roboczy>/kolizje-zebrane.md
   ```
2. Sprzeczności między zbiorami (wypisane przez skrypt) oraz propozycje naruszające istniejące zasady projektu rozstrzygnij samodzielnie według hierarchii:
   1. **Słownik pojęć projektu** (`GLOSSARY.md` / `slownik-pojec.md` / `know-how/firma.md`),
   2. **Przewodnik stylu / UI projektu** (jeśli istnieje),
   3. **Wniosek z raportu zbioru i słownika języka**.
3. Podziel propozycje na dwie grupy:
   - **Pytania decyzyjne (wymagają wyboru człowieka):** rozdział znaczeń między dwa bliskie słowa, zmiana etykiety głównego przycisku/kolumny powtarzanej w wielu miejscach, dopisanie nowej reguły do przewodnika stylu.
   - **Pakiet jednoznaczny:** pojedyncze odstające sformułowania wynikające wprost ze słownika języka lub z istniejącego słownika projektu — zapisz je zwięźle jako **listę reguł zamiany** (`„stare” → „nowe” (kontekst)`), a nie surową listę setek wierszy.
4. Utwórz plik `<katalog-roboczy>/decyzje.md` zawierający: rozstrzygnięte sprzeczności (z podstawą), tabelę pytań z rekomendacją, reguły pakietu jednoznacznego, propozycje odrzucone oraz planowany zakres wdrożenia.

**Kryterium ukończenia Kroku 3:** gotowy plik `decyzje.md`, w którym do pytań dla właściciela trafiły wyłącznie prawdziwe wybory projektowe.

---

## Krok 4. Decyzje właściciela

1. Zadaj pytania o otwarte kolizje:
   - porcjuj po **maksymalnie 4 pytania na jedną turę** (w narzędziach z wielokrotnym wyborem użyj dedykowanego narzędzia pytań; w zwykłym czacie wypisz ponumerowane pytania z opcjami A/B/C);
   - każde pytanie musi być samodzielne: zawierać **konkretny przykład z ekranu lub dokumentu**, **liczbę wystąpień**, **opcję `(Zalecane)` na pierwszym miejscu** z krótkim wyjaśnieniem skutku oraz opcję **`Zostawić bez zmian`**;
   - dodaj jedno pytanie zbiorcze o akceptację **pakietu jednoznacznego** (z możliwością wykluczenia konkretnych punktów) oraz osobne pytanie o zgodę, jeśli proponujesz dopisać nowe reguły do przewodnika stylu/UI.
2. Od razu po otrzymaniu odpowiedzi dopisz sekcję `## Odpowiedzi` w `decyzje.md`, wyraźnie oznaczając miejsca, w których użytkownik wybrał inaczej niż rekomendacja (zmienia to propozycje z TSV).
3. Jeśli uruchomiono tryb **`audit-only`**, zakończ w tym miejscu i podaj w jednym zdaniu ścieżkę do gotowego pliku `decyzje.md`.

**Kryterium ukończenia Kroku 4:** wszystkie punkty w `decyzje.md` mają wiążącą odpowiedź właściciela. **Nigdy nie przechodź do edycji plików projektu bez zatwierdzonych decyzji.**

---

## Krok 5. Wdrożenie zmian

Przeczytaj [`references/brief-wdrozenie.md`](references/brief-wdrozenie.md) przed rozpoczęciem edycji.

1. **Podział pracy:** wdrażaj zmiany tylko w tych warstwach, które należą do badanego zakresu (`Target Scope`). Przy dużym zakresie i dostępnych subagentach rozdziel warstwy równolegle (np. interfejs/tłumaczenia, serwer, dokumentacja — w osobnych kopiach roboczych git, jeśli repozytorium ich używa).
2. **Żelazne zasady edycji** (szczegóły w `references/brief-wdrozenie.md`):
   - **Wiążące są reguły z `decyzje.md`**, a nie same numery wierszy w `zmiany-zebrane.tsv` — wyszukaj wszystkie wystąpienia w badanym zakresie po tekście.
   - **Całe zdania i gramatyka:** dopasuj przypadek, przyimek, rodzaj gramatyczny, zmienne interpolowane (`{nazwa}`, `${...}`) oraz reguły liczby mnogiej w plikach tłumaczeń (ICU `one / few / many`).
   - **Ochrona warstwy technicznej:** zmieniaj wyłącznie napisy widoczne dla człowieka; zostaw bez zmian klucze API/JSON, nazwy kolumn bazy, wartości enumów zapisywane w bazie oraz identyfikatory kluczy tłumaczeń i18n.
   - **Ochrona zasobów współdzielonych (`Shared-Asset Guardrail`):** przy zawężonym zakresie (np. sam moduł płatności) nie nadpisuj wartości globalnego klucza tłumaczeń (`common.*`) używanego poza badanym modułem — wydziel klucz lokalny dla modułu albo zapytaj o rozszerzenie zmiany.
3. **Domknięcie sekwencyjne przez koordynatora (po zakończeniu edycji warstw):**
   - sprawdź, czy żadna zatwierdzona reguła z pakietu jednoznacznego nie została pominięta;
   - **synchronizacja warstw:** weź listę zmienionych komunikatów serwera (`stary → nowy`) i przeszukaj po starych frazach atrapy (`mocks`), testy interfejsu oraz procedury wchodzące w zakres;
   - **kontrola na granicy zakresu (`Cross-Boundary Drift Check`):** jeśli zakres obejmował tylko jedną warstwę lub jeden moduł, zrób szybkie wyszukiwanie *tylko do odczytu* zmienionych fraz w sąsiednich warstwach (np. w mockach UI lub instrukcjach). Nie edytuj plików spoza zakresu bez zgody — odnotuj wykryte miejsca na koniec.

**Kryterium ukończenia Kroku 5:** wszystkie zatwierdzone decyzje są wdrożone w zadanym zakresie bez naruszenia kluczy technicznych i ze spójnymi testami/mockami w zakresie.

---

## Krok 6. Utrwalenie słownika i weryfikacja końcowa

1. **Utrwal ustalenia**, żeby kolejne zmiany nie przywróciły wycofanych słów:
   - zaktualizuj słownik pojęć projektu (`GLOSSARY.md`, `slownik-pojec.md` lub sekcję słownika w `know-how/firma.md`, a istotne rozstrzygnięcia opcjonalnie w `development_notes/decisions/`, jeśli projekt używa `development-notes`);
   - jeśli projekt ma automatyczny test/linter zakazanych słów lub listę dozwolonych czasowników przycisków, zaktualizuj je **dopiero po zatwierdzeniu zmian w tekstach** (wpisuj do zakazów wyłącznie słowa wycofane bezwarunkowo, nigdy słowa zależne od kontekstu).
2. **Sprawdź poprawność:**
   - uruchom testy statyczne i testy zmienionych plików obowiązujące w projekcie (oraz generator zrzutów/spójności dokumentacji, jeśli projekt go posiada i zmieniano napisy przycisków);
   - na poziomie `thorough` zleć niezależny przegląd różnic (`git diff`) pod kątem poprawności językowej całych zdań, interpolacji i przypadkowych zmian w kodzie.
3. **Podsumuj krótko (2–4 zdania):** podaj liczbę wdrożonych decyzji, zaktualizowane obszary/słownik oraz ewentualne ostrzeżenia z kontroli granicy zakresu (*drift check*).
