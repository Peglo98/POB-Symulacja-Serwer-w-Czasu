# Scenariusze Testowe - Symulacja Serwerów Czasu

## Spis treści
1. [Uruchomienie systemu](#1-uruchomienie-systemu)
2. [Testowanie wag serwerów](#2-testowanie-wag-serwerów)
3. [Testowanie błędów](#3-testowanie-błędów)
4. [Scenariusze złożone](#4-scenariusze-złożone)
5. [Pytania na obronę](#5-pytania-na-obronę)

---

## 1. Uruchomienie systemu

### Scenariusz 1.1: Podstawowe uruchomienie
**Kroki:**
1. Uruchom aplikację: `python main.py`

**Oczekiwany rezultat:**
- Pojawia się okno GUI z trzema sekcjami
- 8 serwerów wyświetla aktualny czas (zbliżony do czasu systemowego)
- Komputer centralny pokazuje czas konsensusu
- Wszystkie serwery mają status "OK" (zielona kropka)
- Wszystkie wagi ustawione na 1.0

**Co obserwować:**
- Czasy serwerów powinny być bardzo zbliżone, ale nie identyczne (każdy ma własny dryf)
- Czas konsensusu to średnia ważona wszystkich czasów
- W pasku statusu widać czas systemowy

---

## 2. Testowanie wag serwerów

### Scenariusz 2.1: Zmiana wagi pojedynczego serwera
**Kroki:**
1. Przejdź do zakładki "Wagi"
2. Ustaw wagę Serwera 1 na 10.0 (maksimum)
3. Pozostałe serwery zostaw na 1.0

**Oczekiwany rezultat:**
- Czas konsensusu będzie bliższy czasowi Serwera 1
- Formuła: `consensus = (S1*10 + S2*1 + ... + S8*1) / (10+1+1+1+1+1+1+1)`
- Serwer 1 ma ~60% wpływu na wynik

**Weryfikacja:**
- Jeśli Serwer 1 ma czas 12:00:00.100, a pozostałe ~12:00:00.000
- Konsensus będzie bliższy 12:00:00.060 (przesunięty w stronę S1)

### Scenariusz 2.2: Wyłączenie serwera przez wagę 0
**Kroki:**
1. Ustaw wagę Serwera 1 na 0.0

**Oczekiwany rezultat:**
- Serwer 1 nie wpływa na konsensus (waga = 0)
- Konsensus obliczany tylko z serwerów 2-8
- Serwer nadal działa i pokazuje swój czas

### Scenariusz 2.3: Reset wag
**Kroki:**
1. Zmień kilka wag na różne wartości
2. Kliknij "Resetuj wszystkie wagi do 1.0"

**Oczekiwany rezultat:**
- Wszystkie wagi wracają do 1.0
- Konsensus staje się prostą średnią arytmetyczną

---

## 3. Testowanie błędów

### Scenariusz 3.1: Błąd DRIFT (Dryf zegara)
**Opis:** Symuluje zegar, który tyka szybciej lub wolniej niż normalnie.

**Kroki:**
1. Zakładka "Błędy" → wybierz "Serwer 1"
2. Wybierz "Dryf zegara"
3. Ustaw mnożnik na 10.0
4. Kliknij "Wstrzyknij błąd"

**Oczekiwany rezultat:**
- Panel Serwera 1 zmienia kolor na czerwony
- Przy "Błąd" pojawia się "Dryf zegara"
- Czas Serwera 1 zaczyna oddalać się od innych serwerów
- Konsensus jest "ciągnięty" w stronę błędnego serwera

**Obserwacja w czasie:**
- Po 10 sekundach różnica może wynosić ~1 sekundę
- Po minucie różnica rośnie znacząco

### Scenariusz 3.2: Błąd FREEZE (Zamrożenie)
**Opis:** Zegar zatrzymuje się na stałej wartości.

**Kroki:**
1. Wybierz "Serwer 2" → "Zamrożenie" → "Wstrzyknij błąd"

**Oczekiwany rezultat:**
- Czas Serwera 2 przestaje się zmieniać
- Timestamp pozostaje stały
- Pozostałe serwery działają normalnie
- Konsensus jest opóźniony (ciągnięty przez zamrożony czas)

**Weryfikacja:**
- Obserwuj przez 10 sekund - czas S2 się nie zmienia
- Konsensus jest mniejszy niż powinien być

### Scenariusz 3.3: Błąd RANDOM (Losowe wartości)
**Opis:** Serwer zwraca losowe, nieprzewidywalne wartości.

**Kroki:**
1. Wybierz "Serwer 3" → "Losowe wartości"
2. Ustaw zakres na 100.0 (±100 sekund)
3. "Wstrzyknij błąd"

**Oczekiwany rezultat:**
- Czas Serwera 3 skacze chaotycznie
- Wartości mogą być z przeszłości lub przyszłości
- Konsensus staje się niestabilny (skacze)

**Obserwacja:**
- Czas S3 zmienia się o dziesiątki sekund co aktualizację
- To symuluje uszkodzony zegar lub zakłócenia transmisji

### Scenariusz 3.4: Błąd OFFSET (Stałe przesunięcie)
**Opis:** Zegar jest przesunięty o stałą wartość (np. zła strefa czasowa).

**Kroki:**
1. Wybierz "Serwer 4" → "Stałe przesunięcie"
2. Ustaw przesunięcie na 60.0 (60 sekund = 1 minuta)
3. "Wstrzyknij błąd"

**Oczekiwany rezultat:**
- Czas Serwera 4 jest dokładnie 1 minutę do przodu
- Różnica pozostaje stała (nie rośnie)
- Konsensus jest przesunięty o ~7.5 sekundy (60/8)

**Weryfikacja:**
- S4 pokazuje np. 12:01:00 gdy inne pokazują 12:00:00
- Przesunięcie jest stałe i przewidywalne

### Scenariusz 3.5: Błąd BYZANTINE (Bizantyjski)
**Opis:** Najbardziej podstępny błąd - serwer zachowuje się niespójnie.

**Kroki:**
1. Wybierz "Serwer 5" → "Błąd bizantyjski"
2. Ustaw prawdopodobieństwo na 0.5 (50%)
3. Ustaw odchylenie na 50.0
4. "Wstrzyknij błąd"

**Oczekiwany rezultat:**
- Serwer 5 czasami zwraca poprawny czas, czasami błędny
- Trudno wykryć, bo nie zawsze się myli
- Konsensus jest nieprzewidywalnie zakłócany

**Obserwacja:**
- ~50% odczytów jest poprawnych
- ~50% odczytów jest przesunięte o losową wartość do ±50s

### Scenariusz 3.6: Błąd w komputerze centralnym
**Kroki:**
1. Wybierz "Centralny" → dowolny typ błędu
2. "Wstrzyknij błąd"

**Oczekiwany rezultat:**
- Serwery działają poprawnie
- Konsensus jest błędny
- To pokazuje, że nawet poprawne dane źródłowe mogą dać zły wynik

---

## 4. Scenariusze złożone

### Scenariusz 4.1: Odporność na pojedynczy błąd
**Cel:** Pokazać, że system toleruje 1 błędny serwer.

**Kroki:**
1. Wstrzyknij błąd OFFSET (+300s) do Serwera 1
2. Obserwuj konsensus

**Analiza:**
- Konsensus = (S1+300 + S2 + S3 + ... + S8) / 8
- Błąd wpływa na wynik: +300/8 = +37.5s
- System nadal działa, ale z błędem ~37.5s

**Wniosek:** Przy równych wagach, 1 błędny serwer z 8 powoduje błąd ~12.5%

### Scenariusz 4.2: Redukcja wpływu błędnego serwera
**Cel:** Pokazać użycie wag do minimalizacji błędu.

**Kroki:**
1. Wstrzyknij błąd OFFSET (+300s) do Serwera 1
2. Ustaw wagę Serwera 1 na 0.1 (zamiast 1.0)

**Analiza:**
- Konsensus = (S1*0.1 + S2*1 + ... + S8*1) / (0.1+7)
- Błąd: 300*0.1/7.1 ≈ +4.2s (zamiast +37.5s)

**Wniosek:** Zmniejszenie wagi podejrzanego serwera redukuje jego wpływ

### Scenariusz 4.3: Całkowite wyłączenie błędnego serwera
**Kroki:**
1. Wstrzyknij błąd do Serwera 1
2. Zakładka "System" → odznacz "Serwer 1"

**Oczekiwany rezultat:**
- Serwer 1 staje się nieaktywny (szary)
- Konsensus obliczany tylko z S2-S8
- Błąd całkowicie wyeliminowany

### Scenariusz 4.4: Wiele błędów jednocześnie
**Cel:** Pokazać degradację systemu przy wielu błędach.

**Kroki:**
1. Wstrzyknij DRIFT do S1
2. Wstrzyknij FREEZE do S2
3. Wstrzyknij RANDOM do S3
4. Obserwuj konsensus

**Oczekiwany rezultat:**
- 3 z 8 serwerów są błędne (37.5%)
- Konsensus jest bardzo niestabilny
- System nie jest w stanie podać wiarygodnego czasu

**Wniosek:** System toleruje ~1-2 błędne serwery, przy 3+ staje się zawodny

### Scenariusz 4.5: Synchronizacja po usunięciu błędów
**Kroki:**
1. Wstrzyknij kilka błędów
2. Kliknij "Usuń wszystkie" (zakładka Błędy)
3. Kliknij "Synchronizuj wszystkie" (zakładka Czasy)

**Oczekiwany rezultat:**
- Wszystkie błędy usunięte
- Wszystkie serwery zsynchronizowane do czasu systemowego
- System wraca do normalnego działania

---

## 5. Pytania na obronę

### Architektura i komunikacja

**P: Jak realizowana jest komunikacja między elementami systemu?**
> Przez pamięć dzieloną z semaforami. Klasa `SharedMemory` używa `threading.Lock()` do synchronizacji dostępu. Każdy serwer i komputer centralny to osobny wątek, który czyta/zapisuje do wspólnej struktury danych.

**P: Dlaczego użyto wątków zamiast procesów?**
> Wątki współdzielą pamięć, co upraszcza komunikację. Dla symulacji to wystarczające. Procesy wymagałyby bardziej skomplikowanych mechanizmów IPC (np. multiprocessing.Queue).

**P: Jak działa semafor w tym systemie?**
> `threading.Lock()` zapewnia wzajemne wykluczanie. Przed zapisem/odczytem wątek wywołuje `lock.acquire()`, po zakończeniu `lock.release()`. Używamy context managera `with lock:` dla bezpieczeństwa.

### Algorytm głosowania

**P: Jaki algorytm jest używany do wyznaczania konsensusu?**
> Średnia ważona: `consensus = Σ(time_i * weight_i) / Σ(weight_i)`. Każdy serwer ma przypisaną wagę określającą jego wiarygodność.

**P: Dlaczego średnia ważona a nie np. mediana?**
> Średnia ważona pozwala na gradację zaufania do serwerów. Mediana jest odporna na wartości odstające, ale nie pozwala na różnicowanie wag. W pliku `central_computer.py` są też alternatywne algorytmy (mediana, średnia obcięta).

**P: Jak wagi wpływają na wynik?**
> Serwer z wagą 10 ma 10x większy wpływ niż serwer z wagą 1. Waga 0 całkowicie wyłącza serwer z głosowania.

### Błędy i odporność

**P: Jakie rodzaje błędów obsługuje system?**
> 5 typów:
> - DRIFT - przyspieszone/spowolnione tykanie zegara
> - FREEZE - zatrzymanie zegara
> - RANDOM - losowe wartości
> - OFFSET - stałe przesunięcie
> - BYZANTINE - niespójne zachowanie (czasem poprawny, czasem błędny)

**P: Który błąd jest najtrudniejszy do wykrycia?**
> Bizantyjski - serwer czasami działa poprawnie, czasami nie. Trudno go odróżnić od zdrowego serwera na podstawie pojedynczego odczytu.

**P: Ile błędnych serwerów system toleruje?**
> Przy średniej ważonej: teoretycznie dowolną liczbę, ale jakość konsensusu spada proporcjonalnie. Praktycznie: 1-2 serwery z 8 (12-25% błędnych) przy równych wagach.

**P: Jak można zwiększyć odporność systemu?**
> - Zmniejszyć wagę podejrzanych serwerów
> - Całkowicie wyłączyć błędne serwery
> - Użyć algorytmu odpornego na wartości odstające (mediana, średnia obcięta)

### Implementacja

**P: Jak symulowany jest dryf zegara?**
> Każdy serwer ma współczynnik `drift_rate` (losowy, mały). Czas lokalny: `local_time += delta * (1 + drift_rate)`. Dryf 0.001 oznacza 1ms błędu na sekundę.

**P: Dlaczego nie użyto zewnętrznych bibliotek?**
> Wymagania projektu - celem jest symulacja algorytmu, nie użycie gotowych rozwiązań. Wszystko jest napisane od zera używając tylko standardowej biblioteki Python.

**P: Jak często aktualizowane są dane?**
> Serwery: co 100ms. Komputer centralny: co 500ms. GUI: co 100ms.

### Topologia

**P: Co oznacza topologia gwiazdy?**
> Wszystkie serwery satelitarne komunikują się tylko z centralnym komputerem (gwiazdą). Serwery nie komunikują się między sobą. Centralny komputer zbiera dane i oblicza konsensus.

**P: Jakie są zalety/wady topologii gwiazdy?**
> Zalety: prostota, łatwe zarządzanie, centralna kontrola.
> Wady: single point of failure (centralny komputer), brak redundancji.

---

## Szybka ściągawka - co pokazać na obronie

1. **Start systemu** - wszystko zielone, czasy zbliżone
2. **Zmiana wag** - pokazać wpływ na konsensus
3. **Błąd FREEZE** - czas stoi, konsensus się "opóźnia"
4. **Błąd OFFSET** - stałe przesunięcie, przewidywalny wpływ
5. **Błąd RANDOM** - chaos, konsensus skacze
6. **Błąd BYZANTINE** - podstępny, trudny do wykrycia
7. **Wyłączenie serwera** - eliminacja błędu
8. **Reset systemu** - powrót do normalności

**Kluczowe liczby:**
- 8 serwerów satelitarnych
- 1 komputer centralny
- 5 typów błędów
- Aktualizacja: 100-500ms
- Algorytm: średnia ważona

