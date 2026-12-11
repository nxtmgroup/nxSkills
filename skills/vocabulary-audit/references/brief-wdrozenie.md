# Instrukcja bezpiecznego wdrożenia (`brief-wdrozenie.md`)

Ten dokument obowiązuje każdego wykonawcę wprowadzającego zatwierdzone zmiany w kodzie, plikach tłumaczeń lub dokumentach.

## 1. Co jest źródłem prawdy

- **Wiążące są wyłącznie zatwierdzone odpowiedzi i reguły w `decyzje.md`** (zwróć szczególną uwagę na odpowiedzi właściciela inne niż pierwotna rekomendacja oraz na sekcję propozycji odrzuconych).
- Plik `zmiany-zebrane.tsv` jest **listą pomocniczą, a nie kompletną**:
  - numery wierszy mogą być przesunięte — szukaj zawsze po tekście;
  - każdą przyjętą regułę decyzji zastosuj do **wszystkich wystąpień w swoim obszarze i zakresie (`Target Scope`)**, także tych, których badacz nie wypisał pojedynczo w TSV (np. w testach jednostkowych, e2e i atrapach tej warstwy).

## 2. Gramatyka, fleksja i zmienne w napisach

Nigdy nie używaj ślepego „znajdź i zamień” na pojedynczym wyrazie bez przeczytania całego zdania:

- **Rząd czasownika i przyimki:** zmiana czasownika często wymaga zmiany przypadka i dodania przyimka (np. *„Opuścić formularz bez zapisu?”* → *„Wyjść z formularza bez zapisu?”*, *„Cancel subscription”* → *„Unsubscribe from plan”*).
- **Rodzaj gramatyczny i uzgodnienie:** przy zmianie rzeczownika (np. *status* → *stan*, *wiadomość* → *komunikat*, *notatka* → *uwagi*) dopasuj wszystkie przymiotniki, zaimki i czasowniki w czasie przeszłym (*został / została / zostały*) w tym samym zdaniu.
- **Zmienne interpolowane (`{nazwa}`, `${...}`, `%s`, `{{count}}`):** zachowaj identyczne nazwy zmiennych podstawianych do szablonu. Sprawdź w kodzie, co jest podstawiane pod zmienną na początku zdania (`${label} został usunięty`), żeby zmiana rodzaju rzeczownika nie popsuła zdania w czasie działania programu.
- **Liczba mnoga w tłumaczeniach (ICU / gettext):** w plikach i18n zaktualizuj wszystkie warianty liczby mnogiej (`one`, `few`, `many`, `other` / `msgid_plural`).
- **Spójność ekranu:** jeśli zmieniasz czasownik na przycisku, tym samym czasownikiem nazwij tytuł okna potwierdzenia oraz powiadomienie (toast) o wykonaniu tej akcji.

## 3. Czego nie wolno zmieniać

Zmiana słownictwa dotyczy **wyłącznie warstwy tekstów widocznych dla człowieka**. Zostaw bez zmian:
- nazwy pól i kluczy w kontraktach API / JSON / GraphQL, adresy URL i kody błędów (`error_code`),
- nazwy tabel i kolumn bazy danych oraz **wartości tekstowe zapisywane trwale w bazie** (np. wartości enumów statusu w kolumnie `status = 'pending'`, typy zdarzeń w dzienniku audytowym),
- nazwy zmiennych, klas, funkcji i flag konfiguracyjnych,
- **identyfikatory kluczy w plikach tłumaczeń i18n** (zmieniasz wartość po prawej stronie klucza, np. `"orders.cancel_btn": "Wycofaj zamówienie"`, a nie sam klucz `orders.cancel_btn`).

*Wyjątek dla publicznego kontraktu API:* jeśli zmiana opisu pola lub komunikatu w backendzie modyfikuje wygenerowany plik kontraktu (np. `openapi.json`), wyraźnie zaznacz to w raporcie końcowym.

## 4. Pliki tłumaczeń i18n i zasoby współdzielone

- **Klucz używany w dwóch różnych znaczeniach:** przed zmianą wartości klucza i18n sprawdź w kodzie wszystkie miejsca jego użycia. Jeśli cztery ekrany używają klucza zgodnie z definicją, a jeden ekran używa go w znaczeniu odstającym — **nie zmieniaj wspólnego klucza dla wszystkich**, tylko utwórz nowy, precyzyjny klucz dla ekranu odstającego.
- **Praca w zawężonym zakresie (`Shared-Asset Guardrail`):** jeśli audyt dotyczy tylko jednego modułu (np. *płatności*), a trafienie pochodzi ze wspólnego klucza lub komponentu używanego w całym systemie (`common.*`, `shared/ConfirmDialog`), nie zmieniaj go globalnie bez zgody — wydziel lokalny napis/klucz dla badanego modułu albo zgłoś pozycję koordynatorowi.

## 5. Co zwrócić koordynatorowi po zakończeniu edycji

Każdy wykonawca kończy pracę uruchomieniem szybkich sprawdzeń swojej warstwy (typecheck / linter / testy zmienionych plików) i zwraca krótki meldunek (do 20 wierszy):
1. Liczba zmienionych plików i wynik uruchomionych testów.
2. **Tabela zmienionych komunikatów na styku warstw (`stary tekst → nowy tekst`)** — obowiązkowa szczególnie dla wykonawcy backendu, aby koordynator mógł zsynchronizować atrapy (`mocks`), testy frontendu i treść procedur użytkownika.
3. Nowe czasowniki dodane na przyciski (jeśli projekt prowadzi listę dozwolonych czasowników UI) oraz ewentualne pozycje świadomie pominięte z krótkim uzasadnieniem.
