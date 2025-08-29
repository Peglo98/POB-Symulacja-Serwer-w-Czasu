#!/usr/bin/env python3
"""
Symulacja pracy 8 serwerów czasu w topologii gwiazdy z komputerem centralnym.
System Przetwarzania Odpornego na Błędy (POB).

Autor: Student
Przedmiot: Systemy/Przetwarzanie Odporne Na Błędy
"""

import time
import sys

from shared_memory import SharedMemory
from time_server import TimeServerManager
from central_computer import CentralComputer
from error_injector import ErrorInjector
from gui.main_window import MainWindow


def print_banner() -> None:
    """Wyświetla baner startowy."""
    banner = """
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║              SYMULACJA SERWERÓW CZASU - SYSTEM POB                   ║
║                                                                      ║
║   Topologia: Gwiazda z 8 serwerami satelitarnymi                     ║
║   Algorytm: Głosowanie ważone (średnia ważona)                       ║
║   Komunikacja: Pamięć dzielona z semaforami                          ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def initialize_system():
    """
    Inicjalizuje wszystkie komponenty systemu.
    
    Returns:
        Tuple zawierający wszystkie komponenty systemu
    """
    print("[INIT] Inicjalizacja pamięci dzielonej...")
    shared_memory = SharedMemory()
    
    print("[INIT] Inicjalizacja menedżera serwerów czasu...")
    server_manager = TimeServerManager(shared_memory)
    server_manager.create_servers()
    
    print("[INIT] Inicjalizacja komputera centralnego...")
    central_computer = CentralComputer(shared_memory)
    
    print("[INIT] Inicjalizacja modułu wstrzykiwania błędów...")
    error_injector = ErrorInjector(shared_memory)
    
    return shared_memory, server_manager, central_computer, error_injector


def start_threads(server_manager: TimeServerManager, 
                  central_computer: CentralComputer) -> None:
    """
    Uruchamia wszystkie wątki systemu.
    
    Args:
        server_manager: Menedżer serwerów czasu
        central_computer: Komputer centralny
    """
    print("[START] Uruchamianie serwerów czasu...")
    server_manager.start_all()
    
    print("[START] Uruchamianie komputera centralnego...")
    central_computer.start()
    
    # Krótkie opóźnienie na inicjalizację
    time.sleep(0.5)
    print("[START] Wszystkie wątki uruchomione.")


def stop_threads(shared_memory: SharedMemory,
                 server_manager: TimeServerManager,
                 central_computer: CentralComputer) -> None:
    """
    Zatrzymuje wszystkie wątki systemu.
    
    Args:
        shared_memory: Pamięć dzielona
        server_manager: Menedżer serwerów
        central_computer: Komputer centralny
    """
    print("[STOP] Zatrzymywanie systemu...")
    
    # Sygnalizuj zatrzymanie
    shared_memory.stop()
    
    # Zatrzymaj wątki
    server_manager.stop_all()
    central_computer.stop()
    
    # Czekaj na zakończenie wątków
    time.sleep(0.5)
    print("[STOP] System zatrzymany.")


def main() -> int:
    """
    Główna funkcja programu.
    
    Returns:
        Kod wyjścia (0 = sukces)
    """
    print_banner()
    
    try:
        # Inicjalizacja systemu
        shared_memory, server_manager, central_computer, error_injector = initialize_system()
        
        # Uruchomienie wątków
        start_threads(server_manager, central_computer)
        
        # Inicjalizacja czasów serwerów
        print("[INIT] Synchronizacja czasów serwerów...")
        server_manager.reset_all_times(time.time())
        
        # Tworzenie i uruchamianie GUI
        print("[GUI] Uruchamianie interfejsu graficznego...")
        main_window = MainWindow(
            shared_memory,
            error_injector,
            server_manager,
            central_computer
        )
        main_window.create()
        
        print("[GUI] System gotowy do pracy.")
        print("-" * 50)
        
        # Uruchom główną pętlę GUI
        main_window.run()
        
        # Po zamknięciu GUI - zatrzymanie systemu
        stop_threads(shared_memory, server_manager, central_computer)
        
        print("[END] Program zakończony pomyślnie.")
        return 0
        
    except KeyboardInterrupt:
        print("\n[INT] Przerwano przez użytkownika.")
        return 130
    except Exception as e:
        print(f"[ERROR] Błąd krytyczny: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

