# Sprawozdanie z projektu
## Systemy/Przetwarzanie Odporne Na Błędy

**Temat:** Symulacja pracy 8 serwerów czasu połączonych w topologii gwiazdy z centralnym komputerem wyznaczającym najbardziej prawdopodobny czas w drodze głosowania.

**Autor:** [Imię i Nazwisko]

**Data:** [Data oddania]

---

## Spis treści
1. [Opis zadania](#1-opis-zadania)
2. [Wymagania projektowe](#2-wymagania-projektowe)
3. [Architektura systemu](#3-architektura-systemu)
4. [Implementacja](#4-implementacja)
5. [Typy błędów](#5-typy-błędów)
6. [Interfejs użytkownika](#6-interfejs-użytkownika)
7. [Demonstracja działania](#7-demonstracja-działania)
8. [Wnioski](#8-wnioski)

---

## 1. Opis zadania

Celem projektu jest symulacja pracy **8 serwerów czasu** połączonych w **topologii gwiazdy** z **centralnym komputerem**, który wyznacza najbardziej prawdopodobny czas metodą **głosowania ważonego**.

### Założenia zadania:
- 8 serwerów satelitarnych generujących lokalne wartości czasu
- 1 komputer centralny obliczający konsensus
- Możliwość ustawienia wag dla każdego serwera
- Algorytm głosowania: średnia ważona

### Topologia gwiazdy:
```
        [Serwer 1]    [Serwer 2]    [Serwer 3]    [Serwer 4]
              \            |            |            /
               \           |            |           /
                +----------+------------+----------+
                           |
                    [KOMPUTER CENTRALNY]
                           |
                +----------+------------+----------+
               /           |            |           \
              /            |            |            \
        [Serwer 5]    [Serwer 6]    [Serwer 7]    [Serwer 8]
```

---

## 2. Wymagania projektowe

### 2.1 System kontroli wersji Git
| Wymaganie | Realizacja |
|-----------|------------|
| Projekt umieszczony w repozytorium Git | ✅ Projekt znajduje się w repozytorium z pełną historią commitów |

### 2.2 Język programowania
| Wymaganie | Realizacja |
|-----------|------------|
| Dowolny język programowania | ✅ Python 3.13 |
| Brak zewnętrznych bibliotek | ✅ Wykorzystano tylko standardową bibliotekę Python |

**Użyte moduły standardowej biblioteki:**
- `threading` - wątki i semafory
- `tkinter` - interfejs graficzny
- `time` - operacje czasowe
- `random` - generowanie dryfu i błędów
- `enum` - typy wyliczeniowe

### 2.3 Komunikacja między elementami
| Wymaganie | Realizacja |
|-----------|------------|
| TCP/IP lub pamięć dzielona z semaforami | ✅ Pamięć dzielona z semaforami (`threading.Lock`) |

**Implementacja:**
```python
class SharedMemory:
    def __init__(self):
        self._lock = threading.Lock()  # Semafor
        self._servers = [ServerData(i) for i in range(8)]
        self._central = CentralData()
    
    def get_server_time(self, server_id):
        with self._lock:  # Bezpieczny dostęp
            return self._servers[server_id].local_time
```

### 2.4 Osobne wątki/procesy
| Wymaganie | Realizacja |
|-----------|------------|
| Każdy element jako osobny wątek/proces | ✅ 8 wątków serwerów + 1 wątek centralny |

**Struktura wątków:**
- `TimeServer` - klasa dziedzicząca po `threading.Thread`
- `CentralComputer` - klasa dziedzicząca po `threading.Thread`
- Główny wątek GUI (tkinter mainloop)

### 2.5 Symulacja algorytmu
| Wymaganie | Realizacja |
|-----------|------------|
| Wierna symulacja, nie gotowe biblioteki | ✅ Algorytm średniej ważonej zaimplementowany od zera |

**Algorytm głosowania:**
```python
def calculate_consensus(self):
    servers_data = self.shared_memory.get_active_servers_data()
    total_weight = 0
    weighted_sum = 0
    
    for server in servers_data:
        weight = server['weight']
        server_time = server['time']
        weighted_sum += server_time * weight
        total_weight += weight
    
    if total_weight > 0:
        consensus = weighted_sum / total_weight
```

**Wzór:** `consensus = Σ(time_i × weight_i) / Σ(weight_i)`

### 2.6 Interfejs graficzny
| Wymaganie | Realizacja |
|-----------|------------|
| Monitorowanie pracy elementów | ✅ Panele 8 serwerów + panel centralny |
| Wprowadzanie/usuwanie usterek | ✅ Zakładka "Błędy" z 5 typami błędów |
| Wprowadzanie nowych wartości | ✅ Zakładka "Czasy" + "Wagi" |

### 2.7 Wstrzykiwanie błędów
| Wymaganie | Realizacja |
|-----------|------------|
| Minimum 3 rodzaje błędów | ✅ 5 rodzajów błędów |
| Błędy dla każdego elementu | ✅ Błędy dla serwerów i komputera centralnego |

---

## 3. Architektura systemu

### 3.1 Diagram architektury
```
┌─────────────────────────────────────────────────────────────────┐
│                        INTERFEJS GUI                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ Panel        │  │ Panel        │  │ Panel Sterowania     │  │
│  │ Serwerów     │  │ Centralny    │  │ - Błędy              │  │
│  │ (8 paneli)   │  │              │  │ - Wagi               │  │
│  └──────────────┘  └──────────────┘  │ - Czasy              │  │
│                                       │ - System             │  │
│                                       └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      PAMIĘĆ DZIELONA                             │
│                    (SharedMemory + Lock)                         │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ server_times[8], server_weights[8], server_errors[8]    │   │
│  │ consensus_time, central_error, central_active           │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  TimeServer   │    │  TimeServer   │    │CentralComputer│
│  (wątek 1-8)  │    │  (wątek ...)  │    │   (wątek)     │
│               │    │               │    │               │
│ - local_time  │    │ - local_time  │    │ - consensus   │
│ - drift_rate  │    │ - drift_rate  │    │ - algorithm   │
│ - errors      │    │ - errors      │    │ - errors      │
└───────────────┘    └───────────────┘    └───────────────┘
```

### 3.2 Struktura plików
```
Projekt/
├── main.py              # Punkt wejścia, integracja komponentów
├── shared_memory.py     # Pamięć dzielona z semaforami
├── time_server.py       # Klasa serwera czasu (wątek)
├── central_computer.py  # Komputer centralny (wątek)
├── error_injector.py    # Moduł wstrzykiwania błędów
├── gui/
│   ├── __init__.py
│   ├── main_window.py   # Główne okno aplikacji
│   ├── server_panel.py  # Panel pojedynczego serwera
│   └── control_panel.py # Panel sterowania
├── requirements.txt
├── README.md
└── SCENARIUSZE_TESTOWE.md
```

### 3.3 Przepływ danych
1. **Serwery czasu** (co 100ms):
   - Aktualizują lokalny czas z dryfem
   - Aplikują aktywne błędy
   - Zapisują wynik do pamięci dzielonej

2. **Komputer centralny** (co 500ms):
   - Odczytuje czasy wszystkich aktywnych serwerów
   - Oblicza średnią ważoną
   - Aplikuje własne błędy
   - Zapisuje konsensus

3. **GUI** (co 100ms):
   - Odczytuje wszystkie dane
   - Aktualizuje wyświetlanie

---

## 4. Implementacja

### 4.1 Pamięć dzielona (`shared_memory.py`)

Klasa `SharedMemory` zarządza współdzielonymi danymi między wątkami:

```python
class SharedMemory:
    def __init__(self):
        self._lock = threading.Lock()           # Semafor
        self._servers = [ServerData(i) for i in range(8)]
        self._central = CentralData()
```

**Synchronizacja dostępu:**
- Każda operacja odczytu/zapisu używa `with self._lock:`
- Context manager zapewnia automatyczne zwolnienie blokady
- Zapobiega wyścigom (race conditions)

### 4.2 Serwer czasu (`time_server.py`)

```python
class TimeServer(threading.Thread):
    def __init__(self, server_id, shared_memory):
        self.server_id = server_id
        self._local_time = time.time()
        self._drift_rate = random.uniform(-0.001, 0.001)
    
    def run(self):
        while self._running:
            self._update_local_time()
            reported_time = self._apply_error(...)
            self.shared_memory.set_server_time(self.server_id, reported_time)
            time.sleep(0.1)
```

**Symulacja dryfu zegara:**
```python
self._local_time += delta * (1.0 + self._drift_rate)
```
- `drift_rate` = 0.001 oznacza 1ms błędu na sekundę
- Losowa wartość dla każdego serwera symuluje różne zegary

### 4.3 Komputer centralny (`central_computer.py`)

```python
class CentralComputer(threading.Thread):
    def _calculate_consensus(self):
        servers_data = self.shared_memory.get_active_servers_data()
        
        total_weight = sum(s['weight'] for s in servers_data)
        weighted_sum = sum(s['time'] * s['weight'] for s in servers_data)
        
        self._raw_consensus = weighted_sum / total_weight
        final_consensus = self._apply_error(...)
        self.shared_memory.set_consensus_time(final_consensus)
```

---

## 5. Typy błędów

System implementuje **5 typów błędów** zgodnie z wymaganiami (minimum 3):

### 5.1 DRIFT - Dryf zegara
| Parametr | Wartość domyślna |
|----------|------------------|
| Mnożnik | 10.0 |

**Działanie:** Mnoży naturalny dryf zegara przez współczynnik, powodując szybsze oddalanie się czasu.

**Zastosowanie:** Symulacja uszkodzonego oscylatora kwarcowego.

### 5.2 FREEZE - Zamrożenie
| Parametr | Wartość |
|----------|---------|
| Brak | - |

**Działanie:** Czas zatrzymuje się na stałej wartości.

**Zastosowanie:** Symulacja zawieszonego procesu lub zerwanej komunikacji.

### 5.3 RANDOM - Losowe wartości
| Parametr | Wartość domyślna |
|----------|------------------|
| Zakres | ±100 sekund |

**Działanie:** Zwraca losową wartość w zakresie od rzeczywistego czasu.

**Zastosowanie:** Symulacja zakłóceń transmisji lub uszkodzonej pamięci.

### 5.4 OFFSET - Stałe przesunięcie
| Parametr | Wartość domyślna |
|----------|------------------|
| Przesunięcie | 60 sekund |

**Działanie:** Dodaje stałą wartość do czasu.

**Zastosowanie:** Symulacja błędnej konfiguracji strefy czasowej.

### 5.5 BYZANTINE - Błąd bizantyjski
| Parametr | Wartość domyślna |
|----------|------------------|
| Prawdopodobieństwo | 0.5 (50%) |
| Odchylenie | 50 sekund |

**Działanie:** Z określonym prawdopodobieństwem zwraca błędną wartość.

**Zastosowanie:** Najtrudniejszy do wykrycia błąd - serwer czasami działa poprawnie.

---

## 6. Interfejs użytkownika

### 6.1 Układ głównego okna

```
┌──────────────────────────────────────────────────────────────────┐
│              SYMULACJA SERWERÓW CZASU - SYSTEM POB               │
├──────────────────────────────────────────────────────────────────┤
│ ┌─────────────────────┐ ┌──────────────┐ ┌───────────────────┐  │
│ │  SERWERY SATELIT.   │ │   KOMPUTER   │ │ PANEL STEROWANIA  │  │
│ │ ┌────┐┌────┐┌────┐┌─┤ │  CENTRALNY   │ │                   │  │
│ │ │ S1 ││ S2 ││ S3 ││S│ │              │ │ [Błędy] [Wagi]    │  │
│ │ └────┘└────┘└────┘└─┤ │ Konsensus:   │ │ [Czasy] [System]  │  │
│ │ ┌────┐┌────┐┌────┐┌─┤ │ 12:34:56.789 │ │                   │  │
│ │ │ S5 ││ S6 ││ S7 ││S│ │              │ │ ○ Dryf zegara     │  │
│ │ └────┘└────┘└────┘└─┤ │ Status: OK   │ │ ○ Zamrożenie      │  │
│ │                     │ │ Błąd: Brak   │ │ ○ Losowe          │  │
│ └─────────────────────┘ └──────────────┘ │ ○ Przesunięcie    │  │
│                                          │ ○ Bizantyjski     │  │
│                                          │                   │  │
│                                          │ [Wstrzyknij błąd] │  │
│                                          └───────────────────┘  │
├──────────────────────────────────────────────────────────────────┤
│ System uruchomiony                          Czas: 12:34:56      │
└──────────────────────────────────────────────────────────────────┘
```

### 6.2 Panel serwera
Każdy z 8 paneli serwerów wyświetla:
- Identyfikator serwera (S1-S8)
- Aktualny czas lokalny (HH:MM:SS.mmm)
- Timestamp (wartość numeryczna)
- Status (OK/WYŁ) z kolorowym wskaźnikiem
- Przypisaną wagę
- Współczynnik dryfu
- Aktywny błąd (jeśli jest)

### 6.3 Zakładki panelu sterowania

| Zakładka | Funkcjonalność |
|----------|----------------|
| **Błędy** | Wybór celu, typu błędu, parametrów, wstrzykiwanie/usuwanie |
| **Wagi** | Suwaki 0.0-10.0 dla każdego serwera |
| **Czasy** | Ustawianie czasu serwera, synchronizacja wszystkich |
| **System** | Włączanie/wyłączanie serwerów, reset systemu |

---

## 7. Demonstracja działania

### 7.1 Uruchomienie systemu

*[Miejsce na zrzut ekranu: główne okno po uruchomieniu]*

**Opis:** Aplikacja po uruchomieniu - wszystkie serwery aktywne, czasy zbliżone do systemowego.

---

### 7.2 Zmiana wag serwerów

*[Miejsce na zrzut ekranu: zakładka Wagi z różnymi wartościami]*

**Opis:** Zmiana wagi Serwera 1 na 10.0 - widoczny wpływ na konsensus.

---

### 7.3 Wstrzyknięcie błędu FREEZE

*[Miejsce na zrzut ekranu: serwer z błędem FREEZE]*

**Opis:** Serwer 2 z błędem zamrożenia - czas zatrzymany, panel czerwony.

---

### 7.4 Wstrzyknięcie błędu OFFSET

*[Miejsce na zrzut ekranu: serwer z błędem OFFSET]*

**Opis:** Serwer 3 z przesunięciem +60s - widoczna różnica czasów.

---

### 7.5 Wstrzyknięcie błędu RANDOM

*[Miejsce na zrzut ekranu: serwer z błędem RANDOM]*

**Opis:** Serwer 4 z losowymi wartościami - czas skacze chaotycznie.

---

### 7.6 Wstrzyknięcie błędu BYZANTINE

*[Miejsce na zrzut ekranu: serwer z błędem BYZANTINE]*

**Opis:** Serwer 5 z błędem bizantyjskim - czasami poprawny, czasami błędny.

---

### 7.7 Wiele błędów jednocześnie

*[Miejsce na zrzut ekranu: system z wieloma błędami]*

**Opis:** Kilka serwerów z różnymi błędami - degradacja jakości konsensusu.

---

### 7.8 Wyłączenie błędnego serwera

*[Miejsce na zrzut ekranu: wyłączony serwer w zakładce System]*

**Opis:** Wyłączenie błędnego serwera przywraca stabilność konsensusu.

---

### 7.9 Błąd w komputerze centralnym

*[Miejsce na zrzut ekranu: błąd wstrzyknięty do centralnego]*

**Opis:** Nawet poprawne dane z serwerów dają błędny konsensus.

---

## 8. Wnioski

### 8.1 Realizacja wymagań

| Wymaganie | Status |
|-----------|--------|
| Repozytorium Git | ✅ Zrealizowane |
| Python bez zewnętrznych bibliotek | ✅ Zrealizowane |
| Pamięć dzielona z semaforami | ✅ Zrealizowane |
| Osobne wątki dla elementów | ✅ Zrealizowane |
| Symulacja algorytmu głosowania | ✅ Zrealizowane |
| GUI z monitorowaniem | ✅ Zrealizowane |
| GUI z wstrzykiwaniem błędów | ✅ Zrealizowane |
| GUI z wprowadzaniem wartości | ✅ Zrealizowane |
| Minimum 3 typy błędów | ✅ 5 typów zaimplementowanych |

### 8.2 Odporność systemu na błędy

Na podstawie przeprowadzonych testów:

1. **1 błędny serwer z 8** (12.5%):
   - System toleruje błąd
   - Konsensus jest przesunięty proporcjonalnie do wagi błędnego serwera
   - Zmniejszenie wagi redukuje wpływ błędu

2. **2-3 błędne serwery** (25-37.5%):
   - System nadal działa, ale jakość konsensusu znacząco spada
   - Zalecane wyłączenie podejrzanych serwerów

3. **Więcej niż 3 błędne serwery** (>37.5%):
   - Konsensus jest niewiarygodny
   - System wymaga interwencji operatora

### 8.3 Mechanizmy zwiększania odporności

1. **Wagi serwerów** - możliwość zmniejszenia wpływu podejrzanego serwera
2. **Wyłączanie serwerów** - całkowita eliminacja błędnego źródła
3. **Synchronizacja** - przywrócenie serwerów do stanu poprawnego

### 8.4 Możliwe rozszerzenia

1. Implementacja algorytmów odpornych na wartości odstające (mediana, średnia obcięta)
2. Automatyczna detekcja anomalii
3. Historia i wykresy czasów
4. Komunikacja TCP/IP zamiast pamięci dzielonej
5. Rozproszone procesy zamiast wątków

---

## Literatura

1. Dokumentacja Python 3 - threading module
2. Dokumentacja Python 3 - tkinter module
3. Lamport, L. "The Byzantine Generals Problem" (1982)
4. Mills, D.L. "Network Time Protocol" RFC 1305

---

*Dokument wygenerowany dla projektu z przedmiotu Systemy/Przetwarzanie Odporne Na Błędy*

