# Symulacja Serwerów Czasu - System POB

System symulacji 8 serwerów czasu połączonych w topologii gwiazdy z centralnym komputerem wyznaczającym najbardziej prawdopodobny czas metodą głosowania ważonego.

## Wymagania

- Python 3.8+
- Tkinter (standardowa biblioteka Python)

## Uruchomienie

```bash
python main.py
```

## Architektura systemu

### Topologia
System składa się z:
- **8 serwerów czasu satelitarnych** - każdy działa jako osobny wątek
- **1 komputer centralny** - oblicza konsensus czasowy

### Komunikacja
Komunikacja między komponentami odbywa się poprzez **pamięć dzieloną** z wykorzystaniem semaforów (`threading.Lock`).

### Algorytm głosowania
Komputer centralny oblicza najbardziej prawdopodobny czas metodą **średniej ważonej**:

```
consensus = Σ(time_i * weight_i) / Σ(weight_i)
```

gdzie:
- `time_i` - czas z serwera i
- `weight_i` - waga serwera i

## Struktura projektu

```
Projekt/
├── main.py              # Punkt wejścia, uruchomienie GUI i wątków
├── time_server.py       # Klasa serwera czasu satelitarnego
├── central_computer.py  # Klasa komputera centralnego
├── shared_memory.py     # Zarządzanie pamięcią dzieloną i semaforami
├── error_injector.py    # Moduł wstrzykiwania błędów
├── gui/
│   ├── __init__.py
│   ├── main_window.py   # Główne okno aplikacji
│   ├── server_panel.py  # Panel pojedynczego serwera
│   └── control_panel.py # Panel sterowania i konfiguracji
└── README.md
```

## Funkcjonalności GUI

### Monitorowanie
- Wyświetlanie czasu lokalnego każdego serwera
- Wyświetlanie czasu konsensusu
- Status aktywności każdego elementu
- Informacje o aktywnych błędach
- Wartości wag serwerów

### Wstrzykiwanie błędów
System obsługuje 5 typów błędów:

| Typ błędu | Opis | Parametry |
|-----------|------|-----------|
| **DRIFT** | Przyspieszony/spowolniony dryf zegara | Mnożnik dryfu |
| **FREEZE** | Zamrożenie czasu na stałej wartości | - |
| **RANDOM** | Losowe wartości czasu | Zakres odchylenia |
| **OFFSET** | Stałe przesunięcie czasu | Wartość offsetu (s) |
| **BYZANTINE** | Błąd bizantyjski - niespójne wartości | Prawdopodobieństwo, odchylenie |

### Konfiguracja
- Ustawianie wag dla każdego serwera (0.0 - 10.0)
- Wprowadzanie nowych wartości czasu
- Włączanie/wyłączanie serwerów
- Włączanie/wyłączanie komputera centralnego
- Reset systemu

## Użyte moduły standardowej biblioteki

- `threading` - wątki i semafory (Lock)
- `tkinter` - interfejs graficzny
- `time` - operacje czasowe
- `random` - generowanie dryfu i błędów
- `enum` - typy wyliczeniowe
- `typing` - adnotacje typów

## Symulacja dryfu zegara

Każdy serwer ma własny współczynnik dryfu (`drift_rate`), który symuluje niedokładność zegara. Czas lokalny jest obliczany jako:

```
local_time += delta * (1.0 + drift_rate)
```

gdzie `delta` to rzeczywisty upływ czasu od ostatniej aktualizacji.

## Autor

Projekt studencki na przedmiot "Systemy/Przetwarzanie Odporne Na Błędy"


# Update
