"""
Moduł pamięci dzielonej z semaforami dla systemu synchronizacji czasu.
Zapewnia bezpieczną komunikację między wątkami serwerów czasu i komputerem centralnym.
"""

import threading
from enum import Enum
from typing import Optional, Dict, Any, List


class ErrorType(Enum):
    """Typy błędów możliwych do wstrzyknięcia."""
    NONE = "none"
    DRIFT = "drift"           # Przyspieszony/spowolniony dryf zegara
    FREEZE = "freeze"         # Zamrożenie czasu
    RANDOM = "random"         # Losowe wartości
    OFFSET = "offset"         # Stałe przesunięcie
    BYZANTINE = "byzantine"   # Błąd bizantyjski


class ServerData:
    """Dane pojedynczego serwera czasu."""
    
    def __init__(self, server_id: int):
        self.server_id = server_id
        self.local_time: float = 0.0
        self.weight: float = 1.0
        self.active: bool = True
        self.error_type: ErrorType = ErrorType.NONE
        self.error_params: Dict[str, Any] = {}
        self.drift_rate: float = 0.0


class CentralData:
    """Dane komputera centralnego."""
    
    def __init__(self):
        self.consensus_time: float = 0.0
        self.active: bool = True
        self.error_type: ErrorType = ErrorType.NONE
        self.error_params: Dict[str, Any] = {}
        self.last_update: float = 0.0


class SharedMemory:
    """
    Klasa zarządzająca pamięcią dzieloną między wątkami.
    Używa threading.Lock() jako semafora do synchronizacji dostępu.
    """
    
    NUM_SERVERS = 8
    
    def __init__(self):
        # Główny semafor do synchronizacji
        self._lock = threading.Lock()
        
        # Dane serwerów satelitarnych
        self._servers: List[ServerData] = [
            ServerData(i) for i in range(self.NUM_SERVERS)
        ]
        
        # Dane komputera centralnego
        self._central = CentralData()
        
        # Flaga do zatrzymania systemu
        self._running = True
        
        # Historia czasów konsensusu (dla wizualizacji)
        self._consensus_history: List[float] = []
        self._max_history = 100
    
    # ============== Metody dostępu do danych serwerów ==============
    
    def get_server_time(self, server_id: int) -> float:
        """Pobiera czas z serwera o podanym ID."""
        with self._lock:
            return self._servers[server_id].local_time
    
    def set_server_time(self, server_id: int, time_value: float) -> None:
        """Ustawia czas serwera o podanym ID."""
        with self._lock:
            self._servers[server_id].local_time = time_value
    
    def get_server_weight(self, server_id: int) -> float:
        """Pobiera wagę serwera."""
        with self._lock:
            return self._servers[server_id].weight
    
    def set_server_weight(self, server_id: int, weight: float) -> None:
        """Ustawia wagę serwera."""
        with self._lock:
            self._servers[server_id].weight = max(0.0, weight)
    
    def get_server_active(self, server_id: int) -> bool:
        """Sprawdza czy serwer jest aktywny."""
        with self._lock:
            return self._servers[server_id].active
    
    def set_server_active(self, server_id: int, active: bool) -> None:
        """Ustawia status aktywności serwera."""
        with self._lock:
            self._servers[server_id].active = active
    
    def get_server_error(self, server_id: int) -> tuple:
        """Pobiera typ błędu i parametry dla serwera."""
        with self._lock:
            server = self._servers[server_id]
            return (server.error_type, server.error_params.copy())
    
    def set_server_error(self, server_id: int, error_type: ErrorType, 
                         params: Optional[Dict[str, Any]] = None) -> None:
        """Ustawia błąd dla serwera."""
        with self._lock:
            self._servers[server_id].error_type = error_type
            self._servers[server_id].error_params = params or {}
    
    def get_server_drift_rate(self, server_id: int) -> float:
        """Pobiera współczynnik dryfu serwera."""
        with self._lock:
            return self._servers[server_id].drift_rate
    
    def set_server_drift_rate(self, server_id: int, drift_rate: float) -> None:
        """Ustawia współczynnik dryfu serwera."""
        with self._lock:
            self._servers[server_id].drift_rate = drift_rate
    
    def get_all_server_data(self) -> List[Dict[str, Any]]:
        """Pobiera dane wszystkich serwerów (atomowo)."""
        with self._lock:
            result = []
            for server in self._servers:
                result.append({
                    'id': server.server_id,
                    'time': server.local_time,
                    'weight': server.weight,
                    'active': server.active,
                    'error_type': server.error_type,
                    'error_params': server.error_params.copy(),
                    'drift_rate': server.drift_rate
                })
            return result
    
    def get_active_servers_data(self) -> List[Dict[str, Any]]:
        """Pobiera dane tylko aktywnych serwerów."""
        with self._lock:
            result = []
            for server in self._servers:
                if server.active:
                    result.append({
                        'id': server.server_id,
                        'time': server.local_time,
                        'weight': server.weight
                    })
            return result
    
    # ============== Metody dostępu do danych centralnego ==============
    
    def get_consensus_time(self) -> float:
        """Pobiera czas konsensusu."""
        with self._lock:
            return self._central.consensus_time
    
    def set_consensus_time(self, time_value: float) -> None:
        """Ustawia czas konsensusu."""
        with self._lock:
            self._central.consensus_time = time_value
            self._consensus_history.append(time_value)
            if len(self._consensus_history) > self._max_history:
                self._consensus_history.pop(0)
    
    def get_central_active(self) -> bool:
        """Sprawdza czy komputer centralny jest aktywny."""
        with self._lock:
            return self._central.active
    
    def set_central_active(self, active: bool) -> None:
        """Ustawia status aktywności komputera centralnego."""
        with self._lock:
            self._central.active = active
    
    def get_central_error(self) -> tuple:
        """Pobiera typ błędu i parametry dla komputera centralnego."""
        with self._lock:
            return (self._central.error_type, self._central.error_params.copy())
    
    def set_central_error(self, error_type: ErrorType,
                          params: Optional[Dict[str, Any]] = None) -> None:
        """Ustawia błąd dla komputera centralnego."""
        with self._lock:
            self._central.error_type = error_type
            self._central.error_params = params or {}
    
    def get_central_last_update(self) -> float:
        """Pobiera czas ostatniej aktualizacji centralnego."""
        with self._lock:
            return self._central.last_update
    
    def set_central_last_update(self, update_time: float) -> None:
        """Ustawia czas ostatniej aktualizacji."""
        with self._lock:
            self._central.last_update = update_time
    
    def get_central_data(self) -> Dict[str, Any]:
        """Pobiera wszystkie dane komputera centralnego."""
        with self._lock:
            return {
                'consensus_time': self._central.consensus_time,
                'active': self._central.active,
                'error_type': self._central.error_type,
                'error_params': self._central.error_params.copy(),
                'last_update': self._central.last_update
            }
    
    # ============== Metody kontroli systemu ==============
    
    def is_running(self) -> bool:
        """Sprawdza czy system działa."""
        with self._lock:
            return self._running
    
    def stop(self) -> None:
        """Zatrzymuje system."""
        with self._lock:
            self._running = False
    
    def start(self) -> None:
        """Uruchamia system."""
        with self._lock:
            self._running = True
    
    def reset(self) -> None:
        """Resetuje system do stanu początkowego."""
        with self._lock:
            for server in self._servers:
                server.local_time = 0.0
                server.weight = 1.0
                server.active = True
                server.error_type = ErrorType.NONE
                server.error_params = {}
            
            self._central.consensus_time = 0.0
            self._central.active = True
            self._central.error_type = ErrorType.NONE
            self._central.error_params = {}
            self._consensus_history.clear()
    
    def get_consensus_history(self) -> List[float]:
        """Pobiera historię czasów konsensusu."""
        with self._lock:
            return self._consensus_history.copy()


# Update
