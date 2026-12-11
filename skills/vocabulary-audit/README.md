# vocabulary-audit

Wersja 1.0.0

## Po co to jest

W projektach rozwijanych przez kilka osób (albo z pomocą AI) słowa szybko się rozjeżdżają: w jednym miejscu przycisk mówi *Anuluj*, w drugim *Wycofaj*, w trzecim *Porzuć*; jeden ekran pokazuje *Status*, sąsiedni *Stan*, a instrukcja dla pracownika pisze jeszcze inaczej. Użytkownicy nie mają wtedy pewności, czy kliknięcie tylko zamknie okno, czy nieodwracalnie skasuje dane.

Ten skill uczy AI porządkować słownictwo w całym projekcie albo wybranym wycinku:
- sprawdza znaczenie słów w **uznanym słowniku języka** (dla polskiego SJP PWN, dla angielskiego Oxford lub Merriam-Webster, dla niemieckiego Duden itd.),
- porównuje je z tym, **co naprawdę dzieje się z obiektem lub sprawą** w kodzie albo procedurze,
- przypisuje każdemu słowu **jedno znaczenie**, a użycia odstające zbiera w czytelną listę decyzji z gotową rekomendacją.

Działa zarówno w **kodzie aplikacji** (frontend, backend, pliki tłumaczeń, testy, dokumentacja), jak i w **dokumentach firmowych** (procedury, regulaminy, instrukcje obsługi, wzory umów).

## Jak to działa

- **Wykrywa język i dobiera słownik:** sam rozpoznaje język tekstów w projekcie i sięga do właściwego słownika normatywnego. Pyta o język i słownik tylko wtedy, gdy projekt jest wielojęzyczny albo wybór nie jest oczywisty.
- **Dwa tryby pracy:**
  - *punktowy* — szybkie rozstrzygnięcie konkretnej pary lub grupy słów (np. *„rozstrzygnij cofnąć vs wycofać”*, *„cancel vs discard w koszyku”*),
  - *przegląd* — pełny wyciąg czasowników, stanów i komunikatów z podziałem na zbiory słów bliskoznacznych.
- **Dowolny zakres:** cały projekt, wybrana warstwa (*tylko frontend*, *komunikaty serwera*, *same procedury*), jeden moduł tematyczny (*moduł płatności*, *reklamacje*) albo tylko bieżąca zmiana na gałęzi (`git diff`). Globalny słownik projektu jest przy tym zawsze czytany, żeby lokalna poprawka nie rozjechała się z resztą firmy.
- **Trzy poziomy dokładności (`effort`):** `quick` (szybka kontrola nowej funkcji lub pary słów), `standard` (domyślny przegląd modułu lub warstwy) oraz `thorough` (pełny audyt przed wydaniem). Możesz też poprosić o sam raport i decyzje (`audit-only`) bez zmiany plików.
- **Człowiek podejmuje tylko prawdziwe decyzje:** oczywiste poprawki lądują we wspólnym pakiecie reguł, a o wybory z kilkoma sensownymi opcjami AI pyta maksymalnie po 4 naraz — zawsze z przykładem, liczbą miejsc i zalecaną opcją na pierwszym miejscu.

## Co powstaje w folderze roboczym

```text
.tmp/vocabulary-audit/     (w repozytorium kodu) albo vocabulary_audit/ (w folderze dokumentów)
├── corpus.jsonl           indeks widocznych napisów (bez komentarzy w kodzie i bez sekretów)
├── zbior-N-<temat>.md     zwięzłe raporty dla grup słów bliskoznacznych
├── zmiany-zebrane.tsv     połączona tabela wszystkich proponowanych zamian
└── decyzje.md             rozstrzygnięte kolizje, pytania, odpowiedzi właściciela i reguły wdrożenia
```

Po zatwierdzeniu i wdrożeniu zmian nowe ustalenia trafiają do słownika pojęć projektu (`GLOSSARY.md`, `slownik-pojec.md` lub `know-how/firma.md`). Jeśli przerwiesz sesję po wygenerowaniu `decyzje.md`, kolejna sesja wznowi pracę od miejsca, w którym skończyłeś.

Przykład wypełnionego przebiegu: [przyklady/vocabulary-audit](../../przyklady/vocabulary-audit/).

## Jak zacząć

1. Zainstaluj skill (instrukcja w [głównym README](../../README.md)).
2. Otwórz folder z projektem lub dokumentami i napisz np.:
   - *„Sprawdź słownictwo w module płatności”*,
   - *„Rozstrzygnij, kiedy w naszej aplikacji piszemy Anuluj, a kiedy Wycofaj i Porzuć”*,
   - *„Zrób szybki przegląd słownictwa zmian na mojej bieżącej gałęzi (quick)”*,
   - *„Przejrzyj słownictwo w folderze procedur obsługi klienta — na razie tylko przygotuj decyzje bez zmiany plików”*.

## Skrypty pomocnicze i bezpieczeństwo

W katalogu `scripts/` znajdują się dwa pomocnicze skrypty w czystym Pythonie 3 (korzystają wyłącznie z biblioteki standardowej, nie instalują żadnych paczek i nie łączą się z internetem):

- **`scripts/extract_strings.py`** — czyta pliki z badanego folderu (kod, pliki tłumaczeń `.json`/`.po`/`.yaml` oraz dokumenty `.md`/`.txt`) i zapisuje w katalogu roboczym plik `corpus.jsonl` z widocznymi napisami. Odrzuca komentarze programistyczne i docstringi, nie modyfikuje żadnych plików źródłowych projektu i **bezwarunkowo pomija pliki mogące zawierać sekrety lub dane dostępowe** (`.env*`, `*.pem`, `*.key`, `*secret*`, `*credential*`, bazy `.db`/`.sqlite`, `.ssh`, `.aws`).
- **`scripts/merge_proposals.py`** — czyta wyłącznie wygenerowane wcześniej raporty Markdown (`zbior-*.md`), sprawdza poprawność ich tabel i składa propozycje do jednego pliku `zmiany-zebrane.tsv`, wypisując ewentualne sprzeczności między zbiorami.

W środowiskach bez dostępu do Pythona (np. zwykły czat z wklejonym tekstem) skill działa bez uruchamiania skryptów.

## Dopasowanie

Otwórz `SKILL.md` lub `references/slowniki.md`, jeśli chcesz narzucić w swojej firmie jeden domyślny słownik, własny katalog roboczy albo dodatkowe wykluczenia plików.
