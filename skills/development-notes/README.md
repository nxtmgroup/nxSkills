# development-notes

Wersja 1.0.0

## Po co to jest

AI nie pamięta poprzedniej rozmowy, a ludzie po miesiącu nie pamiętają, dlaczego wybrali tak, a nie inaczej. Ten skill uczy AI prowadzić w folderze projektu historię decyzji: kontekst, rozważane opcje, wybór i uzasadnienie, razem z planami i ustaleniami z rozmowy. Każda kolejna sesja zaczyna od przeczytania tych notatek, więc nie tłumaczysz wszystkiego od nowa, a wiedza zostaje w firmie, nie w historii czatu.

Przy okazji AI buduje know-how o firmie: procesy, systemy, projekty, ludzie, klienci i partnerzy. To dodatek, ale ważny, bo bez niego decyzji nie da się dobrze zrozumieć.

## Jak to działa

- Niczego nie trzeba wypełniać na start i skill o nic nie wypytuje.
- Pracujesz normalnie. Gdy w rozmowie pada wybór, opcja, powód albo coś o firmie, AI zapisuje to w tle.
- Po każdym zapisie dostajesz jedno zdanie: co zapisano i gdzie.
- Niczego się nie kasuje. Gdy zmieniasz zdanie, stara decyzja zostaje z dopiskiem, co ją zastąpiło.

## Co powstaje w folderze projektu

```
development_notes/     to, co postanawiamy: decyzje, opcje, plany, stan prac
know-how/              to, co wiemy: firma, procesy, systemy, projekty, ludzie, otoczenie
```

Przykład wypełnionego projektu: [przyklady/development-notes](../../przyklady/development-notes/).

## Jak zacząć

1. Zainstaluj skill (instrukcja w [głównym README](../../README.md)).
2. Otwórz projekt, czyli folder z plikami, i pracuj jak zwykle. Możesz też napisać: "Załóż notatki projektu i zapisz, co dziś ustaliliśmy".
3. Następną sesję zacznij od: "Przeczytaj notatki projektu i powiedz, gdzie jesteśmy".

## Czego nie zapisuje

Haseł, kluczy dostępu, danych produkcyjnych i ocen ludzi. O osobach tylko rola i zakres odpowiedzialności.

## Dopasowanie

Otwórz `SKILL.md` i zmień to, co nie pasuje: listę plików w know-how, układ decyzji, statusy. To zwykły tekst.
