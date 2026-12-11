# Instrukcja badania zbioru słów (`brief-badanie.md`)

Ten szablon służy do badania jednego zbioru słów bliskoznacznych (przez subagenta równoległego albo w bieżącej sesji).

## Dane wejściowe dla badacza

Przed startem ustal:
- **Zbiór i lista słów:** np. `zbior-1-konczenie` — lista wszystkich słów w zbiorze.
- **Język i słownik referencyjny:** główny i zapasowy z `references/slowniki.md` oraz poziom `effort` (`quick` / `standard` / `thorough`).
- **Ścieżka indeksu `corpus.jsonl`** oraz **własny podkatalog roboczy** `<katalog-roboczy>/cN/` (każdy równoległy badacz zapisuje pliki pomocnicze wyłącznie we własnym `cN/`, żeby nie nadpisać pracy innych).
- **Obowiązujące hasła ze słownika projektu i przewodnika stylu/UI**, które dotyczą tego zbioru.
- **Ścieżka docelowego raportu:** `<katalog-roboczy>/zbior-N-<temat>.md`.

**Zasada pracy:** badacz **nie zmienia żadnych plików projektu** — tworzy wyłącznie raport oraz pliki pomocnicze w `<katalog-roboczy>/cN/`.

---

## Kroki badania dla każdego słowa w zbiorze

1. **Znaczenie słownikowe:**
   - Na poziomie `thorough` sprawdź każde słowo w wybranym słowniku; na poziomie `standard` sprawdź wszystkie słowa wieloznaczne i wchodzące w kolizje; na poziomie `quick` sięgaj do słownika zewnętrznego tylko przy sporze znaczeniowym.
   - Zapisz krótki, jednozdaniowy wyciąg znaczeń istotnych dla aplikacji lub procesów firmy.
2. **Wyszukanie wszystkich form w indeksie:**
   - Użyj skryptu `extract_strings.py query --index <corpus.jsonl> --pattern '<wzorzec>' -i --save-tsv <katalog-roboczy>/cN/<slowo>.tsv --limit 25`.
   - Uwzględnij wszystkie formy odmiany typowe dla badanego języka (zobacz tabelę w `references/slowniki.md`). Dzięki `--save-tsv` masz dokładną liczbę wystąpień i pełną listę na dysku bez przeładowywania okna kontekstowego.
3. **Grupowanie według rzeczywistego skutku („co dzieje się z obiektem lub sprawą?”):**
   - Nie poprzestawaj na brzmieniu napisu. Rozdziel użycia według skutku:
     - czy obiekt/wpis **znika bez śladu** (np. twarde usunięcie szkicu lub wyczyszczenie pola),
     - czy **zostaje w historii jako nieaktywny / odwołany / zamknięty**,
     - czy **przestaje obowiązywać** przed wywołaniem skutku albo po wywołaniu skutku (cofnięcie vs wycofanie vs korekta),
     - czy **zmienia tylko etap** w swoim cyklu życia,
     - czy **znika wyłącznie z ekranu** (zamknięcie okna, ukrycie panelu bez utraty danych).
   - **Obowiązkowe potwierdzenie w źródle (*Handler Spot-Check*):** zanim zaproponujesz zmianę napisu na przycisku, w komunikacie akcji lub kroku procedury, otwórz oryginalny plik wokół wskazanego wiersza (10–25 linii) i sprawdź, co kod albo procedura faktycznie robi.
4. **Definicja w projekcie i werdykt:**
   - Sformułuj **jedno zdanie**: co dokładnie to słowo znaczy w tym projekcie (kto wykonuje, na czym, z jakim skutkiem) — albo zapisz wprost *„nie używać w tekstach dla użytkownika — zastępuje je X”*.
   - Dla każdej grupy użyć wydaj werdykt: `zgodne` albo `odstające → proponowana fraza` (w pierwszej kolejności wybieraj słowa już obecne w słowniku projektu lub na tym samym ekranie).

---

## Układ raportu `zbior-N-<temat>.md` (zwięzły!)

Trzymaj raport zwięzły (docelowo 120–250 wierszy). Pełne listy zgodnych wystąpień leżą już w `<katalog-roboczy>/cN/*.tsv` — w raporcie podawaj liczby i po 2–3 reprezentatywne przykłady dla grup zgodnych, a **w całości wypisuj tylko użycia odstające**.

```markdown
# Zbiór N. <Nazwa zbioru>

Język i słownik: <język> (<nazwa słownika>). Zakres: <opis zakresu>.

## Tabela zbiorcza

| Słowo | Słownik języka (skrót) | Definicja w projekcie | Użycia | Odstające → fraza |
| --- | --- | --- | --- | --- |
| <słowo> | <skrót znaczeń> | <jedno zdanie> | <liczba> | <brak / skrót zamian (liczba)> |

## <słowo 1>

Słownik: <skrót>. W projekcie: <jedno zdanie>.

| Grupa znaczeniowa (skutek) | Użycia | Przykłady | Werdykt |
| --- | --- | --- | --- |
| A. <opis skutku> | <liczba> (<podział wg prefiksów>) | `UI:plik:12` „…”; `DOCS:plik:34` „…” | zgodne |
| B. <opis skutku> | <liczba> | `SRV:plik:88` „…” | odstające → „…” |

*(powtórz sekcję dla kolejnych słów w zbiorze)*

## Kolizje

- **<Słowo A> vs <Słowo B>:** <opis, gdzie słowa wchodzą sobie w drogę, ile miejsc dotyczy zmiana i jaki podział ról proponujesz>.

## Propozycje zmian

| Lokalizacja | Obecnie | Proponowane | Powód | Pewność |
| --- | --- | --- | --- | --- |
| `UI:ścieżka/plik.tsx:42` | `obecny napis` | `proponowany napis` | krótki powód | T |
| `SRV:ścieżka/plik.py:108` | `obecny komunikat` | `proponowany komunikat` | krótki powód | D |
```

### Zasady tabeli `## Propozycje zmian` (wymagane przez `merge_proposals.py`)

- **Jeden plik/miejsce na jeden wiersz tabeli.** Nie sklejaj kilku ścieżek średnikami w jednej komórce.
- Kolumna `Lokalizacja` musi mieć dokładny format `PREFIKS:ścieżka:wiersz` (lub `PREFIKS:ścieżka` przy dopisaniu nowego hasła do słownika projektu), używając wyłącznie prefiksów ustalonych w Kroku 0 (`UI:`, `I18N:`, `SRV:`, `GUIDE:`, `DOCS:`, `GLOSS:`).
- Kolumna `Pewność`: `T` = zmiana jednoznaczna (kandydat do pakietu jednoznacznego), `D` = wymaga decyzji właściciela (kolizja z wyborem).
- Przed zakończeniem pracy uruchom samokontrolę:
  ```bash
  python3 <ścieżka-skilla>/scripts/merge_proposals.py --check <katalog-roboczy>/zbior-N-<temat>.md
  ```
  i popraw każdy zgłoszony błąd formatu.
- Jeśli działasz jako subagent, w odpowiedzi powrotnej do koordynatora zwróć **maksymalnie 15 wierszy** podsumowania (ścieżka raportu, liczba propozycji `T`/`D` i najważniejsze wykryte kolizje).
