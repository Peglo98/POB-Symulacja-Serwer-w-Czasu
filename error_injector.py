"""
Moduł wstrzykiwania błędów do systemu serwerów czasu.
Obsługuje 5 typów błędów: DRIFT, FREEZE, RANDOM, OFFSET, BYZANTINE.
"""

from shared_memory import SharedMemory, ErrorType
from typing import Optional, Dict, Any


class ErrorInjector:
    """
    Klasa do wstrzykiwania i zarządzania błędami w systemie.
    Umożliwia wstrzykiwanie błędów do serwerów satelitarnych
    oraz komputera centralnego.
    """
    
    # Definicje błędów z domyślnymi parametrami
    ERROR_DEFINITIONS = {
        ErrorType.DRIFT: {
            'name': 'Dryf zegara',
            'description': 'Przyspieszony lub spowolniony dryf zegara',
            'default_params': {'multiplier': 10.0},
            'param_info': {
                'multiplier': {
                    'name': 'Mnożnik dryfu',
                    'type': 'float',
                    'min': 1.0,
                    'max': 100.0,
                    'default': 10.0
                }
            }
        },
        ErrorType.FREEZE: {
            'name': 'Zamrożenie',
            'description': 'Czas zostaje zamrożony na stałej wartości',
            'default_params': {},
            'param_info': {}
        },
        ErrorType.RANDOM: {
            'name': 'Losowe wartości',
            'description': 'Serwer zwraca losowe wartości czasu',
            'default_params': {'range': 100.0},
            'param_info': {
                'range': {
                    'name': 'Zakres odchylenia',
                    'type': 'float',
                    'min': 1.0,
                    'max': 1000.0,
                    'default': 100.0
                }
            }
        },
        ErrorType.OFFSET: {
            'name': 'Stałe przesunięcie',
            'description': 'Czas przesunięty o stałą wartość',
            'default_params': {'offset': 60.0},
            'param_info': {
                'offset': {
                    'name': 'Przesunięcie (sekundy)',
                    'type': 'float',
                    'min': -3600.0,
                    'max': 3600.0,
                    'default': 60.0
                }
            }
        },
        ErrorType.BYZANTINE: {
            'name': 'Błąd bizantyjski',
            'description': 'Serwer zwraca niespójne wartości',
            'default_params': {'probability': 0.5, 'deviation': 50.0},
            'param_info': {
                'probability': {
                    'name': 'Prawdopodobieństwo błędu',
                    'type': 'float',
                    'min': 0.0,
                    'max': 1.0,
                    'default': 0.5
                },
                'deviation': {
                    'name': 'Odchylenie',
                    'type': 'float',
                    'min': 1.0,
                    'max': 500.0,
                    'default': 50.0
                }
            }
        }
    }
    
    def __init__(self, shared_memory: SharedMemory):
        self.shared_memory = shared_memory
    
    def inject_server_error(self, server_id: int, error_type: ErrorType,
                            params: Optional[Dict[str, Any]] = None) -> bool:
        """
        Wstrzykuje błąd do serwera satelitarnego.
        
        Args:
            server_id: ID serwera (0-7)
            error_type: Typ błędu do wstrzyknięcia
            params: Parametry błędu (opcjonalne, użyje domyślnych)
            
        Returns:
            True jeśli błąd został wstrzyknięty pomyślnie
        """
        if not 0 <= server_id < SharedMemory.NUM_SERVERS:
            return False
        
        # Użyj domyślnych parametrów jeśli nie podano
        if params is None and error_type in self.ERROR_DEFINITIONS:
            params = self.ERROR_DEFINITIONS[error_type]['default_params'].copy()
        
        self.shared_memory.set_server_error(server_id, error_type, params)
        return True
    
    def inject_central_error(self, error_type: ErrorType,
                             params: Optional[Dict[str, Any]] = None) -> bool:
        """
        Wstrzykuje błąd do komputera centralnego.
        
        Args:
            error_type: Typ błędu do wstrzyknięcia
            params: Parametry błędu (opcjonalne)
            
        Returns:
            True jeśli błąd został wstrzyknięty pomyślnie
        """
        # Użyj domyślnych parametrów jeśli nie podano
        if params is None and error_type in self.ERROR_DEFINITIONS:
            params = self.ERROR_DEFINITIONS[error_type]['default_params'].copy()
        
        self.shared_memory.set_central_error(error_type, params)
        return True
    
    def clear_server_error(self, server_id: int) -> bool:
        """
        Usuwa błąd z serwera satelitarnego.
        
        Args:
            server_id: ID serwera (0-7)
            
        Returns:
            True jeśli błąd został usunięty pomyślnie
        """
        if not 0 <= server_id < SharedMemory.NUM_SERVERS:
            return False
        
        self.shared_memory.set_server_error(server_id, ErrorType.NONE, {})
        return True
    
    def clear_central_error(self) -> bool:
        """
        Usuwa błąd z komputera centralnego.
        
        Returns:
            True jeśli błąd został usunięty pomyślnie
        """
        self.shared_memory.set_central_error(ErrorType.NONE, {})
        return True
    
    def clear_all_errors(self) -> None:
        """Usuwa wszystkie błędy z systemu."""
        for i in range(SharedMemory.NUM_SERVERS):
            self.clear_server_error(i)
        self.clear_central_error()
    
    def get_server_error_info(self, server_id: int) -> Dict[str, Any]:
        """
        Pobiera informacje o błędzie serwera.
        
        Args:
            server_id: ID serwera (0-7)
            
        Returns:
            Słownik z informacjami o błędzie
        """
        if not 0 <= server_id < SharedMemory.NUM_SERVERS:
            return {'error': 'Invalid server ID'}
        
        error_type, error_params = self.shared_memory.get_server_error(server_id)
        
        return {
            'server_id': server_id,
            'error_type': error_type,
            'error_name': self.get_error_name(error_type),
            'error_params': error_params,
            'has_error': error_type != ErrorType.NONE
        }
    
    def get_central_error_info(self) -> Dict[str, Any]:
        """
        Pobiera informacje o błędzie komputera centralnego.
        
        Returns:
            Słownik z informacjami o błędzie
        """
        error_type, error_params = self.shared_memory.get_central_error()
        
        return {
            'error_type': error_type,
            'error_name': self.get_error_name(error_type),
            'error_params': error_params,
            'has_error': error_type != ErrorType.NONE
        }
    
    def get_all_errors(self) -> Dict[str, Any]:
        """
        Pobiera informacje o wszystkich błędach w systemie.
        
        Returns:
            Słownik z informacjami o błędach
        """
        servers_errors = []
        for i in range(SharedMemory.NUM_SERVERS):
            servers_errors.append(self.get_server_error_info(i))
        
        return {
            'servers': servers_errors,
            'central': self.get_central_error_info()
        }
    
    @classmethod
    def get_error_name(cls, error_type: ErrorType) -> str:
        """
        Zwraca czytelną nazwę błędu.
        
        Args:
            error_type: Typ błędu
            
        Returns:
            Czytelna nazwa błędu
        """
        if error_type == ErrorType.NONE:
            return "Brak błędu"
        
        if error_type in cls.ERROR_DEFINITIONS:
            return cls.ERROR_DEFINITIONS[error_type]['name']
        
        return str(error_type.value)
    
    @classmethod
    def get_error_description(cls, error_type: ErrorType) -> str:
        """
        Zwraca opis błędu.
        
        Args:
            error_type: Typ błędu
            
        Returns:
            Opis błędu
        """
        if error_type == ErrorType.NONE:
            return "Element działa normalnie"
        
        if error_type in cls.ERROR_DEFINITIONS:
            return cls.ERROR_DEFINITIONS[error_type]['description']
        
        return "Nieznany błąd"
    
    @classmethod
    def get_available_errors(cls) -> list:
        """
        Zwraca listę dostępnych typów błędów.
        
        Returns:
            Lista typów błędów z informacjami
        """
        errors = []
        for error_type, info in cls.ERROR_DEFINITIONS.items():
            errors.append({
                'type': error_type,
                'name': info['name'],
                'description': info['description'],
                'default_params': info['default_params'],
                'param_info': info['param_info']
            })
        return errors
    
    @classmethod
    def get_error_params_info(cls, error_type: ErrorType) -> Dict[str, Any]:
        """
        Zwraca informacje o parametrach błędu.
        
        Args:
            error_type: Typ błędu
            
        Returns:
            Słownik z informacjami o parametrach
        """
        if error_type in cls.ERROR_DEFINITIONS:
            return cls.ERROR_DEFINITIONS[error_type]['param_info']
        return {}
    
    def update_error_params(self, server_id: Optional[int], 
                           error_type: ErrorType,
                           params: Dict[str, Any]) -> bool:
        """
        Aktualizuje parametry istniejącego błędu.
        
        Args:
            server_id: ID serwera (None dla centralnego)
            error_type: Typ błędu
            params: Nowe parametry
            
        Returns:
            True jeśli parametry zostały zaktualizowane
        """
        if server_id is not None:
            current_error, current_params = self.shared_memory.get_server_error(server_id)
            if current_error == error_type:
                current_params.update(params)
                self.shared_memory.set_server_error(server_id, error_type, current_params)
                return True
        else:
            current_error, current_params = self.shared_memory.get_central_error()
            if current_error == error_type:
                current_params.update(params)
                self.shared_memory.set_central_error(error_type, current_params)
                return True
        
        return False


def get_error_type_from_string(error_name: str) -> ErrorType:
    """
    Konwertuje nazwę błędu (string) na typ ErrorType.
    
    Args:
        error_name: Nazwa błędu jako string
        
    Returns:
        Odpowiadający ErrorType
    """
    error_map = {
        'none': ErrorType.NONE,
        'drift': ErrorType.DRIFT,
        'freeze': ErrorType.FREEZE,
        'random': ErrorType.RANDOM,
        'offset': ErrorType.OFFSET,
        'byzantine': ErrorType.BYZANTINE
    }
    
    return error_map.get(error_name.lower(), ErrorType.NONE)


# Update
