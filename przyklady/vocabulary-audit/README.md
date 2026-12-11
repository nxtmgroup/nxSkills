# Przykład: vocabulary-audit w działaniu

Firma, aplikacja i ścieżki w tym przykładzie są zmyślone. Tak wyglądają artefakty po przeglądzie słownictwa w **module rezerwacji i zgłoszeń** fikcyjnej firmy **Bursztyn Serwis** (wypożyczalnia i serwis sprzętu biurowego z panelem klienta w React, serwerem w Pythonie i instrukcjami dla konsultantów).

Zespół zauważył, że klienci boją się klikać przycisk *Anuluj* w oknie edycji rezerwacji, bo nie wiedzą, czy zamykają okno bez zapisu, czy odwołują całą rezerwację sprzętu. Uruchomiono przegląd słownictwa dla zbioru słów kończących i odrzucających.

Od czego zacząć czytanie:

1. `vocabulary_audit/zbior-1-konczenie.md` — zwięzły raport z badania słów ze słownikiem języka polskiego (SJP PWN), podziałem użyć według skutku i wykazem kolizji.
2. `vocabulary_audit/decyzje.md` — zestawienie po scaleniu: 3 konkretne pytania zadane właścicielowi produktu, zapisane odpowiedzi (w tym jedna inna niż rekomendacja AI) oraz pakiet jednoznacznych reguł.
3. `GLOSSARY.md` — zaktualizowany słownik pojęć projektu z tabelą terminów zastąpionych, który chroni aplikację przed powrotem starych sformułowań.
