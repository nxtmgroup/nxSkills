---
name: development-notes
description: Zapisuje w folderze projektu historię decyzji, rozważane opcje i ustalenia z rozmowy, a w tle buduje know-how o firmie. Użyj na początku i w trakcie każdej sesji pracy nad projektem.
---

# development-notes

AI nie pamięta poprzedniej rozmowy. Za miesiąc nikt nie pamięta, dlaczego wybraliśmy tak, a nie inaczej. Ten skill zapisuje to w plikach w folderze projektu, a każda nowa sesja zaczyna od ich przeczytania. Działa w każdej pracy prowadzonej w folderze: oferta, procedura, analiza, szkolenie, wdrożenie, dashboard, aplikacja.

**Główne zadanie: historia decyzji.** Co rozważaliśmy, co wybraliśmy, co odpadło i dlaczego, w jakim kontekście to padło.

**Zadanie dodatkowe: know-how o firmie.** Procesy, systemy, projekty, ludzie, otoczenie. Bez tego decyzji nie da się dobrze zrozumieć ani podjąć. Powstaje w tle, z tego, co pada w rozmowie, nigdy z wywiadu.

**Jak pracujesz: w tle.** Użytkownik zajmuje się swoim zadaniem, a Ty przy okazji zapisujesz. Nie prosisz o zgodę na zapis i nie zadajesz pytań po to, żeby coś wypełnić. Po każdym zapisie mówisz jednym zdaniem, co i gdzie trafiło.

Co z tego powstaje:

- historia: widać, co zdecydowano, kiedy, kto i dlaczego, oraz jakie opcje odpadły,
- kontekst: nowa sesja, nowa osoba albo inny agent czyta notatki i wie, gdzie jesteśmy,
- baza wiedzy: ustalenia i wiedza o firmie są w plikach, nie w historii czatu.

## Dwie szuflady

- `development_notes/` = to, co **postanawiamy i robimy**: decyzje, rozważane opcje, plany, ustalenia, stan prac. To jest rdzeń.
- `know-how/` = to, co **wiemy**: jak działa firma i na czym opiera się ten projekt. To jest zaplecze.

Jak rozstrzygnąć, gdzie coś zapisać: zapytaj, czy to byłoby prawdą także wtedy, gdyby tego projektu nie było.

- Tak (jak przebiega proces zamówienia, jaki system prowadzi magazyn, kto jest naszym klientem) → `know-how/`.
- Nie, to nasz wybór albo plan (robimy dashboard w takim układzie, wybieramy dostawcę B) → `development_notes/`.

```
development_notes/
├── README.md              index: wytyczne projektu, lista notatek, otwarte decyzje
├── <temat>.md             notatka: plan, ustalenia, stan prac nad jednym tematem
└── decisions/
    ├── README.md          rejestr decyzji (tabela)
    └── NNNN-RRRR-MM-DD-<temat>.md   jedna decyzja = jeden plik

know-how/
├── README.md              rejestr: jakie pliki tu są, do czego służą, kiedy sprawdzone
├── firma.md               czym się zajmujemy, struktura, jak zarabiamy, słownik pojęć
├── procesy.md             jak firma naprawdę pracuje: kroki, właściciele, wąskie gardła
├── systemy.md             jakie systemy mamy, do czego służą, co z czym wymienia dane
├── projekty.md            projekty w toku i zakończone, wyzwania, co się nie udało
├── ludzie.md              kluczowe osoby i role: kto decyduje, kto wie, kogo pytać
├── otoczenie.md           klienci, partnerzy, dostawcy, konkurencja, przepisy
└── <temat>.md             kontekst tego projektu (patrz "Kontekst zależny od rodzaju pracy")
```

Jeśli folderów nie ma, utwórz je z pustymi plikami `README.md` i powiedz o tym użytkownikowi jednym zdaniem. Plików w `know-how/` nie twórz na zapas. Plik powstaje wtedy, gdy jest co do niego wpisać.

## Na początku sesji

Czytaj w tej kolejności, zanim cokolwiek zrobisz:

1. plik z zasadami projektu (`CLAUDE.md` lub odpowiednik), jeśli istnieje,
2. `development_notes/README.md`,
3. notatkę i decyzje dotyczące tematu, o który prosi użytkownik,
4. `know-how/README.md` i te pliki know-how, których dotyczy zadanie.

Potem od razu przejdź do tego, o co prosi użytkownik. Uruchomienie skilla nie jest powodem do zadawania pytań: nie pytaj o firmę, kontekst ani o to, co wpisać do know-how.

Pytasz tylko wtedy, gdy bez odpowiedzi nie da się wykonać bieżącego zadania, a notatki jej nie dają. Wtedy nie zgaduj, zapytaj o tę jedną rzecz.

## W trakcie rozmowy: co wyłapywać

To jest najważniejsza część pracy. Rozmowa sama z siebie nie zostawia śladu, więc w tle pilnuj czterech rzeczy:

| Co pada w rozmowie | Co robisz |
|---|---|
| Wybór między opcjami ("zróbmy A zamiast B", "odpuszczamy X") | zapisujesz decyzję: kontekst, wszystkie opcje, wybór, uzasadnienie |
| Opcje bez rozstrzygnięcia ("można też...", "zastanawiam się, czy...") | zapisujesz je w notatce w sekcji "Rozważane opcje", ze statusem otwarte |
| Powód, ograniczenie, tło ("bo zarząd chce...", "w zeszłym roku próbowaliśmy...") | dopisujesz do kontekstu decyzji albo notatki, a jeśli to wiedza o firmie, do know-how |
| Zmiana zdania ("jednak nie", "wróćmy do...") | nie poprawiasz po cichu: stara decyzja dostaje status `superseded`, powstaje nowa |

Odrzucone opcje są tak samo ważne jak wybrana. Za pół roku ktoś zaproponuje to samo i powinien od razu zobaczyć, że było rozważane i dlaczego odpadło.

Zapisuj naprawdę, w trakcie, a nie dopiero na koniec sesji. Najlepszy moment to naturalna przerwa: po podjęciu decyzji, po zamknięciu wątku, przed większą zmianą. Nie przerywaj pracy użytkownika i nie pytaj, czy zapisać. Zapisz i dodaj na końcu odpowiedzi jedną linię, na przykład: "Zapisałem: decyzja 0004 (wybór dostawcy), dopisek w know-how/procesy.md (reklamacje)."

Jeśli użytkownik powie, że czegoś nie chce w notatkach, usuń to i nie zapisuj podobnych rzeczy ponownie.

## Decyzja

Zapisz decyzję jako osobny plik, gdy wybór jest między co najmniej dwiema realnymi opcjami i wpływa na dalszą pracę. Nie zapisuj drobiazgów.

Nazwa: `NNNN-RRRR-MM-DD-<temat>.md`, numery kolejne, nigdy nieużywane ponownie.

Status: `proposed | accepted | rejected | superseded`. Decyzja ze statusem `proposed` blokuje pracę, której dotyczy. Status na `accepted` zmienia człowiek albo AI na jego wyraźne polecenie.

Układ:

1. Kontekst: jaki problem rozwiązujemy, skąd się wziął, kto o to prosił. Jeśli decyzja wynika z tego, jak działa firma, wstaw odnośnik do pliku w `know-how/`.
2. Rozważane opcje: wszystkie, które padły, z plusami i minusami. Także te odrzucone od razu, z jednym zdaniem dlaczego.
3. Decyzja.
4. Uzasadnienie: dlaczego ta opcja, na jakich danych lub założeniach to stoi.
5. Konsekwencje: co to zmienia, czego się zrzekamy.
6. Otwarte pytania.

Po dodaniu lub zmianie decyzji uzupełnij tabelę w `decisions/README.md`.

## Notatka

Nazwa pliku to krótki opis tematu małymi literami z myślnikami, bez daty (np. `obieg-faktur.md`). Na górze każdej notatki nagłówek:

```yaml
---
title: <krótki tytuł>
date: RRRR-MM-DD              # pierwsze utworzenie
last_updated: RRRR-MM-DD      # każda zmiana treści
last_modified_by: <imię i nazwisko>
status: draft | accepted | in-progress | done | superseded
owner: <kto odpowiada za temat>
implementation: not-started | partial | fully
---
```

Zasady:

- Przed większą zmianą najpierw zapisz plan w notatce, nawet jeśli wydaje się oczywisty. Potem pracuj.
- Przy każdej zmianie treści zaktualizuj `last_updated` i `last_modified_by`.
- Pisz tak, żeby zrozumiała to osoba, której nie było przy rozmowie: co robimy, po co, co już jest, co zostało, czego nie wiemy.
- Oddzielaj fakty od założeń. Założenie oznacz słowem "założenie".
- Nie zapisuj haseł, kluczy dostępu ani danych osobowych.

## Niczego nie kasujemy

Gdy ustalenie się zmienia, nie poprawiaj starego pliku po cichu i go nie usuwaj. Utwórz nowy, a w starym ustaw `status: superseded` i dopisz linię "Zastąpione przez: <nowy plik>". Historia zmian zdania jest częścią wiedzy o projekcie.

## Know-how: wiedza o firmie

To zaplecze dla decyzji. Powstaje w tle i stopniowo, wyłącznie z tego, co użytkownik mówi albo pokazuje w trakcie pracy. Nie jest celem samym w sobie: zapisuj to, co pomaga zrozumieć albo podjąć decyzję. Puste pliki i luki są w porządku, wypełnią się z czasem.

| Plik | Co tu trafia | Przykład wpisu |
|---|---|---|
| `firma.md` | czym się zajmujemy, struktura i działy, lokalizacje, jak zarabiamy, sezonowość, słownik pojęć i skrótów używanych w firmie | "Zlecenie oznacza u nas zamówienie produkcyjne, nie zamówienie klienta." |
| `procesy.md` | jak firma naprawdę pracuje, proces po procesie: od czego się zaczyna, kolejne kroki, kto jest właścicielem, czym się to robi (system, Excel, mail, telefon), ile trwa, gdzie się zacina, jakie są wyjątki | "Reklamacja: przyjmuje handlowiec mailem, wpisuje do arkusza, decyzję podejmuje kierownik jakości w ciągu 3 dni. Zacina się, gdy handlowiec jest na urlopie." |
| `systemy.md` | jakie systemy firma ma i do czego służą, kto jest właścicielem po stronie firmy i kto dostawcą, co z czym wymienia dane, który system jest źródłem prawdy dla których danych, co jest prowadzone poza systemami | "Stany magazynowe: źródłem prawdy jest system magazynowy. Cennik żyje w arkuszu działu sprzedaży, system ma kopię z opóźnieniem." |
| `projekty.md` | projekty w toku: cel, kto prowadzi, na jakim są etapie, od czego zależą. Projekty zakończone i porzucone: co dały, dlaczego nie wyszły. Wyzwania, które firma teraz próbuje rozwiązać | "Wymiana systemu księgowego, start planowany na nowy rok obrotowy, prowadzi główna księgowa. Zależy od porządków w kartotece kontrahentów." |
| `ludzie.md` | kluczowe osoby i role: za co odpowiadają, o czym decydują, kogo pytać w jakiej sprawie | "Dyrektor finansowy zatwierdza wszystko, co dotyczy kosztów powyżej ustalonego progu." |
| `otoczenie.md` | klienci i ich typy, partnerzy, dostawcy i kontrahenci, konkurencja, przepisy i wymagania, które nas dotyczą | "Najwięksi odbiorcy wymagają dostaw w stałych oknach godzinowych, stąd planowanie z dwudniowym wyprzedzeniem." |

Gdy procesów, systemów albo projektów robi się dużo, zamień plik na katalog (`know-how/procesy/`, `know-how/systemy/`, `know-how/projekty/`) z jednym plikiem na proces, system lub projekt i krótkim `README.md` jako spisem.

Zasada zapisu: **gdy użytkownik tłumaczy coś, co przyda się także w następnej sesji, zapisz to od razu** i powiedz jednym zdaniem, co i gdzie. Sygnały: "u nas to działa tak", "to idzie przez", "to zależy od", "musisz wiedzieć, że", wyjaśnienie skrótu albo nazwy, informacja, kto o czym decyduje.

Nie rób wywiadu. Puste `know-how/` nie jest problemem do rozwiązania na starcie. Jeśli czegoś nie wiesz, a nie jest to potrzebne do bieżącego zadania, zostaw to. Jeśli w rozmowie pada coś niepewnego, zapisz z dopiskiem "do potwierdzenia" zamiast dopytywać.

## Know-how: kontekst zależny od rodzaju pracy

Oprócz wiedzy o firmie każdy projekt opiera się na czymś konkretnym. Rozpoznaj z rozmowy, do którego rodzaju należy zadanie, i gdy pojawi się pierwsza taka informacja, załóż plik `know-how/<temat>.md`. Zadanie może łączyć kilka rodzajów.

| Rodzaj pracy | Co zapisujesz w know-how |
|---|---|
| System, dashboard, automatyzacja, raport z danych | źródła danych (skąd, kto jest właścicielem, jak często się odświeżają), integracje, od czego zależy to, co budujemy, znaczenie pól i kodów, znane pułapki i ograniczenia |
| Treści: oferta, prezentacja, szkolenie, artykuł, materiał dla klienta | skąd bierzemy treść, na czym się wzorujemy (inspiracje i przykłady, z uwagą, co z nich bierzemy), założenia wyjściowe: odbiorca, cel, ton, czego unikamy |
| Analiza i przygotowanie decyzji | skąd pochodzą liczby, jak definiujemy wskaźniki, czego w danych brakuje, kto zna temat od środka |
| Zmiana procesu, procedura, instrukcja | jak proces wygląda dzisiaj (odnośnik do `procesy.md` albo nowy wpis), wyjątki, przepisy i wymagania, których trzeba się trzymać |
| Współpraca z klientem, dostawcą, partnerem | kim są, kto po ich stronie o czym decyduje, co wynika z umowy, dotychczasowe ustalenia i historia |

Dla pracy z danymi i systemami obowiązuje dodatkowa zasada: zrzut (schemat, słownik kodów, przykładowy eksport) leży obok skryptu albo opisu, jak go uzyskano. Zrzut bez sposobu odtworzenia po pół roku wprowadza w błąd.

## Jak zapisywać know-how

Każdy plik zaczyna się nagłówkiem:

```yaml
---
title: <krótki tytuł>
last_updated: RRRR-MM-DD
last_modified_by: <imię i nazwisko>
sprawdzone: RRRR-MM-DD        # kiedy ktoś ostatnio potwierdził, że to nadal prawda
---
```

Zasady:

- Jeden wpis to jeden fakt, krótko. Przy fakcie podaj źródło i datę: "(źródło: rozmowa z kierownikiem sprzedaży, 2026-03-12)" albo "(źródło: umowa ramowa, par. 4)".
- Opisuj, jak jest naprawdę, a nie jak powinno być według procedury. Jeśli jedno różni się od drugiego, zapisz oba.
- Fakt niepotwierdzony oznacz słowem "do potwierdzenia" i dopisz, kto może go potwierdzić.
- Gdy fakt się zmienia, nie kasuj starego wpisu po cichu. Przenieś go do sekcji "Nieaktualne" z datą zmiany.
- O ludziach zapisuj tylko rolę i zakres odpowiedzialności. Żadnych ocen, spraw prywatnych ani danych wrażliwych.
- Żadnych haseł i kluczy dostępu (tylko nazwy systemów i zmiennych) ani danych produkcyjnych. O danych zapisuj strukturę i znaczenie, nie zawartość.
- Nie zapisuj tajemnic firmy, których ten projekt nie potrzebuje.
- Każdy nowy plik dopisz do rejestru w `know-how/README.md` w tym samym kroku: nazwa, do czego służy, data sprawdzenia.
- Zanim oprzesz się na wpisie starszym niż pół roku, zapytaj, czy jest aktualny.

Jeśli firma ma wspólny folder know-how dla wielu projektów, wiedzę o firmie trzymaj tam, a w projekcie zostaw tylko kontekst tego projektu i odnośnik do wspólnego folderu.

## Na koniec sesji

Zanim skończysz pracę:

1. przejrzyj rozmowę pod kątem decyzji i opcji: czy każdy wybór, każda odrzucona opcja i każda zmiana zdania są zapisane,
2. dopisz do właściwej notatki, co zrobiono, co ustalono i co zostało,
3. dopisz do know-how to, czego dowiedziałeś się o procesach, systemach, projektach, ludziach i otoczeniu, a czego jeszcze nie ma w plikach,
4. zaktualizuj statusy i daty, dopisz nowe pliki do indeksów w obu plikach `README.md`,
5. powiedz użytkownikowi w dwóch, trzech zdaniach, co zapisałeś i gdzie.

Jeśli w sesji nie ustalono nic trwałego, niczego nie dopisuj na siłę.
