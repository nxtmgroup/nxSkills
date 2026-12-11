# nxSkills

Skille dla firm, które chcą świadomie prowadzić projekty z AI: budować kontekst, zapisywać decyzje i pracować efektywnie, zamiast zaczynać każdą rozmowę od zera.

Skill to folder z plikiem `SKILL.md`, czyli instrukcją napisaną zwykłym tekstem. AI czyta ją wtedy, gdy zadanie do niej pasuje. Nie trzeba umieć programować, żeby skill przeczytać, zrozumieć i dopasować do siebie.

## Dostępne skille

| Skill | Co robi | Wersja |
|---|---|---|
| [development-notes](skills/development-notes/) | Zapisuje w folderze projektu historię decyzji, rozważane opcje i ustalenia z rozmowy, a w tle buduje know-how o firmie | 1.0.0 |
| [vocabulary-audit](skills/vocabulary-audit/) | Weryfikuje i ujednolica słownictwo w kodzie lub dokumentach na podstawie uznanego słownika języka | 1.0.0 |

Kolejne będą dochodzić. Zmiany opisuje [CHANGELOG.md](CHANGELOG.md).

## Skąd wziąć paczkę

Do instalacji potrzebny jest plik `.zip` ze skillem. Dwie drogi:

- **Gotowa paczka:** w zakładce [Releases](../../releases) pobierz plik `<nazwa-skilla>.zip` z najnowszego wydania.
- **Samodzielnie:** pobierz repozytorium i spakuj katalog skilla, np. `skills/development-notes`, tak żeby w archiwum był katalog `development-notes` z plikiem `SKILL.md` w środku. To samo zrobi polecenie `python tools/build_zips.py`, paczki trafią do katalogu `dist/`.

Zanim wgrasz jakikolwiek skill, także ten, otwórz `SKILL.md` i przeczytaj, co każe robić AI. To dobra praktyka przy każdym skillu z zewnątrz.

## Instalacja w Claude

Dotyczy aplikacji Claude w przeglądarce, na komputerze i w telefonie. Stan na grudzień 2026, nazwy w menu mogą się zmienić. Aktualna instrukcja: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

1. Otwórz **Customize > Skills**.
2. Kliknij **+**, potem **Create skill**, potem **Upload a skill**.
3. Wskaż pobrany plik `.zip`.
4. Skill pojawi się na liście. Przełącznikiem można go włączać i wyłączać.

W planach Team i Enterprise skille musi dopuścić właściciel organizacji (**Organization settings > Plugins & skills**). Może też wgrać skill raz dla wszystkich pracowników.

### Claude Code

Skopiuj katalog skilla do projektu albo do katalogu domowego:

```
<projekt>/.claude/skills/development-notes/SKILL.md     skill tylko w tym projekcie
~/.claude/skills/development-notes/SKILL.md             skill we wszystkich projektach
```

## Instalacja w ChatGPT

Stan na grudzień 2026. Skille w ChatGPT są dostępne w planach Business, Enterprise, Healthcare i Edu, o ile administrator ich nie wyłączył. Aktualna instrukcja: [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).

1. W panelu bocznym wybierz **Plugins**, potem **Skills**.
2. Wybierz **Create**, potem **Upload from your computer**.
3. Wskaż pobrany plik `.zip`. ChatGPT sprawdzi paczkę, zanim ją udostępni.
4. Skill można wywołać wprost, wpisując `@` i jego nazwę, albo zostawić ChatGPT wybór.

Skille osobiste dodaje się osobno w aplikacji na komputer i osobno w wersji przeglądarkowej i mobilnej, nie synchronizują się same.

### Gdy Twój plan nie ma skilli

Skill to zwykły tekst. Otwórz `SKILL.md`, skopiuj całą treść i wklej ją do instrukcji projektu (Projects) albo własnego GPT. To obejście, nie pełna instalacja: działa, ale AI nie włączy takiej instrukcji samo w innych rozmowach.

## Inne narzędzia

Format `SKILL.md` jest otwartym standardem (Agent Skills). Narzędzia, które go obsługują, przyjmują ten sam katalog albo tę samą paczkę. Tam, gdzie skilli nie ma, zostaje wklejenie treści `SKILL.md` do instrukcji.

## Gdzie skille działają najlepiej

Większość skilli z tego repozytorium zapisuje pliki w folderze projektu. Potrzebują więc środowiska, w którym AI ma dostęp do folderu: aplikacji na komputer z podłączonym katalogiem, Claude Code, Codex albo podobnego narzędzia. W zwykłym czacie bez dostępu do plików skill poprowadzi rozmowę według tych samych zasad, ale notatki trzeba będzie zapisać samodzielnie.

## Struktura repozytorium

```
skills/<nazwa>/SKILL.md      instrukcja dla AI (to trafia do paczki)
skills/<nazwa>/README.md     opis dla człowieka
przyklady/<nazwa>/           przykład działania na fikcyjnej firmie
docs/                        zasady pisania skilli
tools/build_zips.py          budowanie paczek .zip
```

## Dopasowanie do siebie

Skille są punktem wyjścia. Zmień nazwy plików, kategorie i zasady tak, żeby pasowały do Twojej firmy. Jeśli coś u Ciebie nie działa albo masz lepszy pomysł, otwórz zgłoszenie (Issues).

## Licencja

[MIT](LICENSE). Możesz używać, zmieniać i rozpowszechniać skille, także komercyjnie, pod warunkiem zachowania informacji o autorze i licencji.

## Autor

Tomasz Wolfram, [tomasz.wolfram.pl](https://tomasz.wolfram.pl). Repozytorium prowadzi NXTM Group.
