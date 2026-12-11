# Badanie słownictwa – decyzje (moduł rezerwacji i zgłoszeń)

Raport wejściowy: `zbior-1-konczenie.md` (12 propozycji w 3 warstwach: `UI`, `SRV`, `DOCS`).

## Sprzeczności rozstrzygnięte automatycznie wg słownika projektu

| Sprawa | W raporcie | Rozstrzygnięcie | Podstawa |
| --- | --- | --- | --- |
| Nazwa stanu wyłączonego sprzętu | „nieaktywny” | zostaje „nieaktywny”, przycisk „Dezaktywuj” | obecna kolumna stanu w katalogu sprzętu używa już pary `aktywny / nieaktywny` |

## Pytania do właściciela

| # | Sprawa | Przykład i skala | Opcja zalecana |
| --- | --- | --- | --- |
| P1 | Podwójne „Anuluj” w oknie anulowania rezerwacji | Okno *Anulować rezerwację?* (2 miejsca: UI + instrukcja) | **„Wróć do rezerwacji”** jako przycisk rezygnacji; w zwykłych oknach bez kolizji zostaje „Anuluj” |
| P2 | Rozdział: szkic vs rezerwacja vs zgłoszenie | 5 miejsc w UI i instrukcjach | **Porzuć** = niezłożony szkic (znika); **Anuluj** = złożona rezerwacja; **Wycofaj** = oczekujące zgłoszenie klienta |
| P3 | Wyłączenie modelu sprzętu z oferty | 2 miejsca w katalogu sprzętu | **„Dezaktywuj”** (spójnie ze stanem *nieaktywny*) |
| P4 | Pakiet jednoznaczny | 5 drobnych poprawek według reguł poniżej | Wdrożyć w całości |

## Odpowiedzi właściciela

| # | Decyzja |
| --- | --- |
| P1 | Przyjęto zalecane: przycisk rezygnacji **„Wróć do rezerwacji”**, zwykłe okna zachowują „Anuluj”. |
| P2 | Przyjęto zalecane: **Porzuć szkic** / **Anuluj rezerwację** / **Wycofaj zgłoszenie**; toast zawsze tym samym czasownikiem co przycisk. |
| P3 | **Inaczej niż zalecane:** w katalogu sprzętu użyć **„Ukryj w ofercie”** (stan w katalogu zostaje *nieaktywny*, ale dla opiekuna katalogu „Dezaktywuj” brzmi jak zdalne wyłączenie fizycznej drukarki u klienta). |
| P4 | Pakiet jednoznaczny – wdrożyć cały. |

## Pakiet jednoznaczny (P4) – zatwierdzone reguły

- Wyjście z formularza przed pierwszym zapisem: `„Porzuć bez zapisu”` → `„Wyjdź bez zapisu”`.
- Opróżnienie opcjonalnego pola formularza: `„Usuń numer telefonu”` → `„Wyczyść numer telefonu”` (toast: `„Wyczyszczono…”`).
- Błąd walidacji po stronie serwera: bez słowa `„odrzucone”` (zarezerwowanego dla decyzji konsultanta) — podać konkretny powód nieprawidłowej wartości pola.

## Zakres wdrożenia

- `UI` (komponenty React + atrapy testowe komunikatów serwera)
- `SRV` (komunikaty walidacji w `tickets/validators.py` + test jednostkowy walidatora)
- `DOCS` (`instrukcje/nowa-rezerwacja.md`, `instrukcje/zmiana-rezerwacji.md`, `instrukcje/katalog-sprzetu.md`)
- `GLOSS` (dopisanie haseł i tabeli terminów zastąpionych w `GLOSSARY.md`)
