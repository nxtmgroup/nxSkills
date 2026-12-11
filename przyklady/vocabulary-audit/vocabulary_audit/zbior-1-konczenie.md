# Zbiór 1. Kończenie, wycofywanie i odrzucanie

Język i słownik: polski (Słownik języka polskiego PWN). Zakres: moduł rezerwacji i zgłoszeń (`UI`, `SRV`, `DOCS`).

## Tabela zbiorcza

| Słowo | Słownik języka (skrót) | Definicja w projekcie | Użycia | Odstające → fraza |
| --- | --- | --- | --- | --- |
| anulować | uznać coś za niebyłe lub nieważne | odwołać złożoną rezerwację sprzętu albo zamknąć zwykłe okno dialogowe bez wykonania akcji | 28 | w oknie odwołania rezerwacji przycisk rezygnacji → „Wróć do rezerwacji” (2); szkic formularza → „Porzuć szkic” (3) |
| wycofać | odwołać coś, zabrać z obiegu | odstąpić od własnego zgłoszenia serwisowego, zanim technik przyjął je do realizacji | 9 | wyłączenie urządzenia z oferty → „Dezaktywuj sprzęt” (2) |
| porzucić | zostawić coś, przestać się czymś zajmować | skasować zapisany roboczy szkic rezerwacji przed jego złożeniem | 6 | wyjście z pustego formularza przed pierwszym zapisem → „Wyjdź bez zapisu” (2) |
| odrzucić | nie przyjąć propozycji lub wniosku | odmówić realizacji zgłoszenia lub wniosku przez pracownika obsługi (z podaniem przyczyny) | 11 | błąd walidacji formularza przez serwer → „Odmowa: …” / komunikat błędu (3) |
| usunąć | zabrać coś z jakiegoś miejsca, zlikwidować | trwale skasować załącznik albo pozycję z roboczego szkicu | 19 | wyczyszczenie opcjonalnego pola numeru telefonu → „Wyczyść numer” (2) |

## anulować

Słownik: uznać coś za niebyłe, odwołać. W projekcie: (1) odwołać złożoną rezerwację sprzętu (zostaje w historii jako *anulowana*); (2) standardowy przycisk rezygnacji w oknach dialogowych, z wyjątkiem okien, w których główna akcja sama nazywa się „Anuluj…”.

| Grupa znaczeniowa (skutek) | Użycia | Przykłady | Werdykt |
| --- | --- | --- | --- |
| A. odwołanie złożonej rezerwacji (zostaje w historii) | 11 (UI: 5, SRV: 2, DOCS: 4) | `UI:reservations/ReservationCard.tsx:84` „Anuluj rezerwację”; `SRV:reservations/service.py:142` „Anulowano rezerwację {code}.” | zgodne |
| B. zamknięcie zwykłego okna dialogowego bez zmian | 12 (UI: 12) | `UI:tickets/AssignModal.tsx:61` „Anuluj” obok „Przypisz technika” | zgodne |
| C. zamknięcie okna potwierdzającego anulowanie rezerwacji | 2 (UI: 2) | `UI:reservations/CancelDialog.tsx:47` przycisk „Anuluj” obok „Anuluj rezerwację” | odstające → „Wróć do rezerwacji” |
| D. skasowanie niezłożonego szkicu rezerwacji | 3 (UI: 2, DOCS: 1) | `UI:reservations/DraftBanner.tsx:29` „Anuluj szkic” | odstające → „Porzuć szkic” |

## wycofać

Słownik: odwołać własne oświadczenie lub wniosek, wyłączyć z obiegu. W projekcie: odstąpić jako klient od własnego zgłoszenia serwisowego, dopóki ma stan *oczekujące*.

| Grupa znaczeniowa (skutek) | Użycia | Przykłady | Werdykt |
| --- | --- | --- | --- |
| A. odstąpienie klienta od oczekującego zgłoszenia | 7 (UI: 3, SRV: 2, DOCS: 2) | `UI:tickets/TicketActions.tsx:52` „Wycofaj zgłoszenie” | zgodne |
| B. ukrycie modelu sprzętu w katalogu wypożyczalni | 2 (UI: 1, DOCS: 1) | `UI:catalog/DeviceRow.tsx:91` „Wycofaj z katalogu” | odstające → „Dezaktywuj sprzęt” |

## Kolizje

- **Anuluj vs Wróć w oknie anulowania rezerwacji:** w `UI:reservations/CancelDialog.tsx:47` obok siebie stoją przyciski *„Anuluj”* i *„Anuluj rezerwację”*. Klient nie wie, który z nich zachowuje rezerwację. Propozycja: przycisk bezpiecznego powrotu nazwać *„Wróć do rezerwacji”*.
- **Anulować (rezerwację) vs Wycofać (zgłoszenie) vs Porzucić (szkic):** trzy słowa bywają mieszane w procedurach konsultantów. Propozycja podziału: *porzucić* = niezłożony szkic (znika), *wycofać* = własne zgłoszenie serwisowe przed podjęciem przez technika, *anulować* = złożoną rezerwację sprzętu.
- **Odrzucić vs Odmowa:** *odrzucić* oznacza świadomą decyzję konsultanta, natomiast automatyczna blokada reguły na serwerze to *odmowa* (np. brak wolnych urządzeń w wybranym terminie).

## Propozycje zmian

| Lokalizacja | Obecnie | Proponowane | Powód | Pewność |
| --- | --- | --- | --- | --- |
| `UI:reservations/CancelDialog.tsx:47` | `Anuluj` | `Wróć do rezerwacji` | kolizja z głównym przyciskiem „Anuluj rezerwację” w tym samym oknie | D |
| `DOCS:instrukcje/zmiana-rezerwacji.md:34` | `kliknij Anuluj, jeśli nie chcesz anulować rezerwacji` | `kliknij Wróć do rezerwacji, aby zachować rezerwację` | spójność z oknem potwierdzenia | D |
| `UI:reservations/DraftBanner.tsx:29` | `Anuluj szkic` | `Porzuć szkic` | szkic nie został jeszcze złożony; znika bez śladu w historii | D |
| `UI:reservations/DraftBanner.tsx:30` | `Anulowano szkic rezerwacji` | `Porzucono szkic rezerwacji` | powiadomienie tym samym czasownikiem co przycisk | D |
| `DOCS:instrukcje/nowa-rezerwacja.md:58` | `możesz anulować roboczy szkic` | `możesz porzucić roboczy szkic` | rozdział szkicu od złożonej rezerwacji | D |
| `UI:catalog/DeviceRow.tsx:91` | `Wycofaj z katalogu` | `Dezaktywuj` | sprzęt zostaje w historii dawnych wypożyczeń jako nieaktywny | D |
| `DOCS:instrukcje/katalog-sprzetu.md:22` | `wycofaj urządzenie z katalogu` | `dezaktywuj urządzenie w katalogu` | spójność ze stanem „nieaktywny” w tabeli katalogu | D |
| `UI:reservations/UnsavedModal.tsx:19` | `Porzuć bez zapisu` | `Wyjdź bez zapisu` | przed pierwszym zapisem nie istnieje żaden szkic do porzucenia | T |
| `DOCS:instrukcje/nowa-rezerwacja.md:19` | `Wybierz Porzuć bez zapisu` | `Wybierz Wyjdź bez zapisu` | spójność z przyciskiem w oknie wyjścia | T |
| `SRV:tickets/validators.py:77` | `Zgłoszenie odrzucone przez walidację daty.` | `Nieprawidłowa data zgłoszenia – wybierz dzień roboczy.` | „odrzucone” jest zarezerwowane dla decyzji konsultanta | T |
| `UI:profile/ContactForm.tsx:64` | `Usuń numer telefonu` | `Wyczyść numer telefonu` | opróżnia opcjonalne pole formularza, nie usuwa rekordu konta | T |
| `UI:profile/ContactForm.tsx:68` | `Usunięto numer telefonu` | `Wyczyszczono numer telefonu` | powiadomienie zgodne z nazwą czynności | T |
