# Zasady pisania skilli w nxSkills

Krótka konwencja, żeby kolejne skille były spójne.

## Dla kogo piszemy

Dla firm, które chcą świadomie prowadzić projekty z AI. Użytkownik nie musi być programistą. Skill ma działać w pracy biurowej tak samo jak w projekcie technicznym.

## Struktura

- Jeden skill to jeden katalog w `skills/`. Nazwa katalogu po angielsku, małymi literami, z myślnikami.
- `SKILL.md`: instrukcja dla AI. Zaczyna się nagłówkiem z polami `name` (równe nazwie katalogu) i `description` (do 200 znaków: co robi i kiedy go użyć).
- `README.md` w katalogu skilla: opis dla człowieka. Po co to jest, jak zacząć, czego się spodziewać. Nie trafia do paczki.
- Przykład użycia w `przyklady/<nazwa-skilla>/`, na fikcyjnej firmie.

## Treść

- Po polsku, prostym językiem. Termin techniczny wyjaśniamy jednym zdaniem.
- Mówimy AI, co ma zrobić i dlaczego. Sam zakaz bez powodu działa słabo.
- Konkret zamiast ogólnika: nazwy plików, układ nagłówków, przykład wpisu.
- Skill nie wypytuje użytkownika bez potrzeby. Pyta tylko wtedy, gdy bez odpowiedzi nie da się wykonać zadania.
- Skill informuje, co zrobił. Jedno zdanie, bez raportu.
- Żadnych danych prawdziwych firm ani osób w przykładach.

## Bezpieczeństwo

- Skill nie każe zapisywać haseł, kluczy dostępu ani danych osobowych poza rolą i zakresem odpowiedzialności.
- Jeśli skill zawiera skrypty, opisujemy w README, co robią i do czego mają dostęp.

## Wydanie

1. Zmień `SKILL.md`, dopisz wpis w `CHANGELOG.md`.
2. Sprawdź lokalnie: `python tools/build_zips.py`.
3. Oznacz wersję tagiem `<nazwa-skilla>-v<wersja>`, np. `development-notes-v1.0.1`. Paczka `.zip` zbuduje się sama i trafi do wydania.
