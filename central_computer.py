"""
Moduł komputera centralnego.
Odpowiada za obliczanie najbardziej prawdopodobnego czasu
poprzez głosowanie ważone serwerów satelitarnych.
"""

import threading
import time
import random
from shared_memory import SharedMemory, ErrorType


class CentralComputer(threading.Thread):
    """
    Komputer centralny działający jako osobny wątek.
    Zbiera czasy z serwerów satelitarnych i oblicza konsensus
    metodą średniej ważonej.
    """
    
    def __init__(self, shared_memory: SharedMemory):
        super().__init__(daemon=True)
        self.shared_memory = shared_memory
        
        # Interwał aktualizacji (500ms)
        self._update_interval: float = 0.5
        
        # Flaga działania
        self._running: bool = True
        
        # Ostatni obliczony konsensus (przed błędami)
        self._raw_consensus: float = 0.0
        
        # Zamrożona wartość (dla błędu FREEZE)
        self._frozen_consensus: float = 0.0
        
        # Statystyki
        self._total_calculations: int = 0
        self._last_calculation_time: float = 0.0
        
        # Nazwa wątku
        self.name = "CentralComputer"
    
    def run(self) -> None:
        """Główna pętla wątku komputera centralnego."""
        while self._running and self.shared_memory.is_running():
            try:
                # Sprawdź czy komputer centralny jest aktywny
                if self.shared_memory.get_central_active():
                    # Oblicz konsensus
                    self._calculate_consensus()
                    
                    # Aktualizuj czas ostatniej aktualizacji
                    self.shared_memory.set_central_last_update(time.time())
                    
                    # Statystyki
                    self._total_calculations += 1
                    self._last_calculation_time = time.time()
                
                # Czekaj na następny cykl
                time.sleep(self._update_interval)
                
            except Exception as e:
                print(f"[CentralComputer] Error: {e}")
                time.sleep(self._update_interval)
    
    def _calculate_consensus(self) -> None:
        """
        Oblicza najbardziej prawdopodobny czas metodą średniej ważonej.
        Formuła: consensus = Σ(time_i * weight_i) / Σ(weight_i)
        """
        # Pobierz dane aktywnych serwerów
        servers_data = self.shared_memory.get_active_servers_data()
        
        if not servers_data:
            # Brak aktywnych serwerów
            return
        
        # Oblicz sumę ważoną
        total_weight: float = 0.0
        weighted_sum: float = 0.0
        
        for server in servers_data:
            weight = server['weight']
            server_time = server['time']
            
            weighted_sum += server_time * weight
            total_weight += weight
        
        # Oblicz średnią ważoną
        if total_weight > 0:
            self._raw_consensus = weighted_sum / total_weight
        else:
            self._raw_consensus = 0.0
        
        # Zastosuj błędy do wyniku
        error_type, error_params = self.shared_memory.get_central_error()
        final_consensus = self._apply_error(error_type, error_params)
        
        # Zapisz wynik do pamięci dzielonej
        self.shared_memory.set_consensus_time(final_consensus)
    
    def _apply_error(self, error_type: ErrorType, error_params: dict) -> float:
        """
        Stosuje błąd do obliczonego konsensusu.
        
        Args:
            error_type: Typ błędu
            error_params: Parametry błędu
            
        Returns:
            Zmodyfikowana wartość konsensusu
        """
        if error_type == ErrorType.NONE:
            return self._raw_consensus
        
        elif error_type == ErrorType.DRIFT:
            # Zwiększony dryf - konsensus oddala się od prawdziwej wartości
            multiplier = error_params.get('multiplier', 0.01)
            drift = (time.time() - self._last_calculation_time) * multiplier
            return self._raw_consensus + drift
        
        elif error_type == ErrorType.FREEZE:
            # Zamrożenie - zwracaj ciągle tę samą wartość
            if self._frozen_consensus == 0.0:
                self._frozen_consensus = self._raw_consensus
            return self._frozen_consensus
        
        elif error_type == ErrorType.RANDOM:
            # Losowe wartości
            offset_range = error_params.get('range', 100.0)
            return self._raw_consensus + random.uniform(-offset_range, offset_range)
        
        elif error_type == ErrorType.OFFSET:
            # Stałe przesunięcie
            offset = error_params.get('offset', 60.0)
            return self._raw_consensus + offset
        
        elif error_type == ErrorType.BYZANTINE:
            # Błąd bizantyjski - czasami zwraca nieprawidłową wartość
            if random.random() < error_params.get('probability', 0.5):
                deviation = error_params.get('deviation', 50.0)
                return self._raw_consensus + random.uniform(-deviation, deviation)
            return self._raw_consensus
        
        return self._raw_consensus
    
    def stop(self) -> None:
        """Zatrzymuje wątek komputera centralnego."""
        self._running = False
    
    def reset_frozen_consensus(self) -> None:
        """Resetuje zamrożony konsensus."""
        self._frozen_consensus = 0.0
    
    def get_raw_consensus(self) -> float:
        """Zwraca surowy konsensus (przed błędami)."""
        return self._raw_consensus
    
    def get_statistics(self) -> dict:
        """Zwraca statystyki pracy komputera centralnego."""
        return {
            'total_calculations': self._total_calculations,
            'last_calculation_time': self._last_calculation_time,
            'raw_consensus': self._raw_consensus
        }
    
    def set_update_interval(self, interval: float) -> None:
        """Ustawia interwał aktualizacji."""
        self._update_interval = max(0.1, interval)
    
    def get_update_interval(self) -> float:
        """Zwraca aktualny interwał aktualizacji."""
        return self._update_interval


class VotingAlgorithm:
    """
    Klasa pomocnicza zawierająca różne warianty algorytmów głosowania.
    Używana głównie do porównań i testów.
    """
    
    @staticmethod
    def weighted_average(times: list, weights: list) -> float:
        """
        Średnia ważona - podstawowy algorytm.
        
        Args:
            times: Lista czasów z serwerów
            weights: Lista wag serwerów
            
        Returns:
            Obliczony czas konsensusu
        """
        if not times or not weights:
            return 0.0
        
        total_weight = sum(weights)
        if total_weight == 0:
            return 0.0
        
        weighted_sum = sum(t * w for t, w in zip(times, weights))
        return weighted_sum / total_weight
    
    @staticmethod
    def simple_average(times: list) -> float:
        """
        Prosta średnia arytmetyczna.
        
        Args:
            times: Lista czasów z serwerów
            
        Returns:
            Średnia arytmetyczna
        """
        if not times:
            return 0.0
        return sum(times) / len(times)
    
    @staticmethod
    def median(times: list) -> float:
        """
        Mediana - odporna na wartości odstające.
        
        Args:
            times: Lista czasów z serwerów
            
        Returns:
            Mediana czasów
        """
        if not times:
            return 0.0
        
        sorted_times = sorted(times)
        n = len(sorted_times)
        
        if n % 2 == 1:
            return sorted_times[n // 2]
        else:
            return (sorted_times[n // 2 - 1] + sorted_times[n // 2]) / 2
    
    @staticmethod
    def trimmed_mean(times: list, trim_percent: float = 0.2) -> float:
        """
        Średnia obcięta - usuwa skrajne wartości.
        
        Args:
            times: Lista czasów z serwerów
            trim_percent: Procent wartości do obcięcia z każdej strony
            
        Returns:
            Średnia obcięta
        """
        if not times:
            return 0.0
        
        sorted_times = sorted(times)
        n = len(sorted_times)
        trim_count = int(n * trim_percent)
        
        if trim_count * 2 >= n:
            # Za mało danych - zwróć medianę
            return VotingAlgorithm.median(times)
        
        trimmed = sorted_times[trim_count:n - trim_count]
        return sum(trimmed) / len(trimmed) if trimmed else 0.0


# Update
