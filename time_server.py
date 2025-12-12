"""
Moduł serwera czasu satelitarnego.
Każdy serwer działa jako osobny wątek z własnym dryfem zegara.
"""

import threading
import time
import random
from shared_memory import SharedMemory, ErrorType


class TimeServer(threading.Thread):
    """
    Serwer czasu satelitarny działający jako osobny wątek.
    Symuluje zegar z dryfem i możliwością wstrzykiwania błędów.
    """
    
    def __init__(self, server_id: int, shared_memory: SharedMemory):
        super().__init__(daemon=True)
        self.server_id = server_id
        self.shared_memory = shared_memory
        
        # Czas lokalny serwera (w sekundach od uruchomienia)
        self._local_time: float = time.time()
        
        # Współczynnik dryfu - mały współczynnik zmieniający szybkość upływu czasu
        # Wartość dodatnia = zegar przyspiesza, ujemna = zegar zwalnia
        self._drift_rate: float = random.uniform(-0.001, 0.001)
        self.shared_memory.set_server_drift_rate(server_id, self._drift_rate)
        
        # Ostatni czas rzeczywisty (do obliczania delty)
        self._last_real_time: float = time.time()
        
        # Zamrożona wartość czasu (dla błędu FREEZE)
        self._frozen_time: float = 0.0
        
        # Interwał aktualizacji (100ms)
        self._update_interval: float = 0.1
        
        # Flaga działania
        self._running: bool = True
        
        # Nazwa wątku dla debugowania
        self.name = f"TimeServer-{server_id}"
    
    def run(self) -> None:
        """Główna pętla wątku serwera czasu."""
        while self._running and self.shared_memory.is_running():
            try:
                # Aktualizuj czas lokalny
                self._update_local_time()
                
                # Pobierz aktualny błąd
                error_type, error_params = self.shared_memory.get_server_error(self.server_id)
                
                # Oblicz czas do zapisania (z uwzględnieniem błędów)
                reported_time = self._apply_error(error_type, error_params)
                
                # Zapisz do pamięci dzielonej (tylko jeśli serwer aktywny)
                if self.shared_memory.get_server_active(self.server_id):
                    self.shared_memory.set_server_time(self.server_id, reported_time)
                
                # Czekaj na następny cykl
                time.sleep(self._update_interval)
                
            except Exception as e:
                # Logowanie błędu (w produkcji użylibyśmy loggera)
                print(f"[TimeServer-{self.server_id}] Error: {e}")
                time.sleep(self._update_interval)
    
    def _update_local_time(self) -> None:
        """Aktualizuje lokalny czas z uwzględnieniem dryfu."""
        current_real_time = time.time()
        delta = current_real_time - self._last_real_time
        self._last_real_time = current_real_time
        
        # Czas lokalny płynie z dryfem
        # Formuła: local_time += delta * (1 + drift_rate)
        self._local_time += delta * (1.0 + self._drift_rate)
    
    def _apply_error(self, error_type: ErrorType, error_params: dict) -> float:
        """
        Stosuje błąd do czasu lokalnego i zwraca zmodyfikowaną wartość.
        
        Args:
            error_type: Typ błędu do zastosowania
            error_params: Parametry błędu
            
        Returns:
            Zmodyfikowana wartość czasu
        """
        if error_type == ErrorType.NONE:
            return self._local_time
        
        elif error_type == ErrorType.DRIFT:
            # Zwiększony/zmniejszony dryf
            multiplier = error_params.get('multiplier', 10.0)
            extra_drift = self._drift_rate * multiplier
            return self._local_time + extra_drift * (time.time() - self._last_real_time)
        
        elif error_type == ErrorType.FREEZE:
            # Zamrożenie czasu - zwracamy zawsze tę samą wartość
            if self._frozen_time == 0.0:
                self._frozen_time = self._local_time
            return self._frozen_time
        
        elif error_type == ErrorType.RANDOM:
            # Losowe wartości w zakresie ±offset od czasu lokalnego
            offset_range = error_params.get('range', 100.0)
            return self._local_time + random.uniform(-offset_range, offset_range)
        
        elif error_type == ErrorType.OFFSET:
            # Stałe przesunięcie
            offset = error_params.get('offset', 60.0)
            return self._local_time + offset
        
        elif error_type == ErrorType.BYZANTINE:
            # Błąd bizantyjski - losowa modyfikacja w zależności od "odbiorcy"
            # Symulujemy to przez losową zmianę przy każdym odczycie
            if random.random() < error_params.get('probability', 0.5):
                deviation = error_params.get('deviation', 50.0)
                return self._local_time + random.uniform(-deviation, deviation)
            return self._local_time
        
        return self._local_time
    
    def stop(self) -> None:
        """Zatrzymuje wątek serwera."""
        self._running = False
    
    def reset_frozen_time(self) -> None:
        """Resetuje zamrożony czas (używane przy usuwaniu błędu FREEZE)."""
        self._frozen_time = 0.0
    
    def set_time(self, new_time: float) -> None:
        """
        Ustawia nowy czas lokalny serwera.
        
        Args:
            new_time: Nowa wartość czasu
        """
        self._local_time = new_time
        self._frozen_time = 0.0  # Reset zamrożonego czasu
    
    def get_local_time(self) -> float:
        """Zwraca aktualny czas lokalny (bez błędów)."""
        return self._local_time
    
    def get_drift_rate(self) -> float:
        """Zwraca współczynnik dryfu."""
        return self._drift_rate
    
    def set_drift_rate(self, drift_rate: float) -> None:
        """Ustawia nowy współczynnik dryfu."""
        self._drift_rate = drift_rate
        self.shared_memory.set_server_drift_rate(self.server_id, drift_rate)


class TimeServerManager:
    """
    Menedżer serwerów czasu - zarządza wszystkimi serwerami satelitarnymi.
    """
    
    def __init__(self, shared_memory: SharedMemory):
        self.shared_memory = shared_memory
        self.servers: list = []
    
    def create_servers(self) -> None:
        """Tworzy wszystkie serwery czasu."""
        for i in range(SharedMemory.NUM_SERVERS):
            server = TimeServer(i, self.shared_memory)
            self.servers.append(server)
    
    def start_all(self) -> None:
        """Uruchamia wszystkie serwery."""
        for server in self.servers:
            if not server.is_alive():
                server.start()
    
    def stop_all(self) -> None:
        """Zatrzymuje wszystkie serwery."""
        for server in self.servers:
            server.stop()
    
    def get_server(self, server_id: int) -> TimeServer:
        """Zwraca serwer o podanym ID."""
        if 0 <= server_id < len(self.servers):
            return self.servers[server_id]
        raise ValueError(f"Invalid server_id: {server_id}")
    
    def set_server_time(self, server_id: int, new_time: float) -> None:
        """Ustawia czas dla określonego serwera."""
        self.get_server(server_id).set_time(new_time)
    
    def reset_all_times(self, base_time: float = None) -> None:
        """Resetuje czasy wszystkich serwerów."""
        if base_time is None:
            base_time = time.time()
        for server in self.servers:
            server.set_time(base_time)


# Update
