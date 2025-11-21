"""
Główne okno aplikacji GUI dla systemu symulacji serwerów czasu.
"""

import tkinter as tk
from tkinter import ttk
import time
from typing import Optional

from shared_memory import SharedMemory
from gui.server_panel import ServerPanel
from gui.control_panel import ControlPanel


class CentralPanel(tk.Frame):
    """Panel wyświetlający dane komputera centralnego."""
    
    def __init__(self, parent, shared_memory: SharedMemory):
        super().__init__(parent, relief=tk.RIDGE, borderwidth=2)
        self.shared_memory = shared_memory
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Konfiguruje interfejs panelu centralnego."""
        # Tytuł
        title = tk.Label(
            self,
            text="KOMPUTER CENTRALNY",
            font=('Helvetica', 12, 'bold'),
            fg='#2c3e50'
        )
        title.pack(pady=10)
        
        # Separator
        sep = ttk.Separator(self, orient='horizontal')
        sep.pack(fill='x', padx=10, pady=5)
        
        # Frame dla danych
        data_frame = tk.Frame(self)
        data_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Czas konsensusu
        tk.Label(
            data_frame,
            text="Czas konsensusu:",
            font=('Helvetica', 10)
        ).pack(anchor='w')
        
        self.consensus_label = tk.Label(
            data_frame,
            text="00:00:00.000",
            font=('Courier', 16, 'bold'),
            fg='#27ae60'
        )
        self.consensus_label.pack(pady=5)
        
        # Czas Unix
        tk.Label(
            data_frame,
            text="Timestamp:",
            font=('Helvetica', 9)
        ).pack(anchor='w')
        
        self.timestamp_label = tk.Label(
            data_frame,
            text="0.000000",
            font=('Courier', 10),
            fg='#7f8c8d'
        )
        self.timestamp_label.pack(pady=2)
        
        # Status
        status_frame = tk.Frame(data_frame)
        status_frame.pack(fill='x', pady=10)
        
        tk.Label(
            status_frame,
            text="Status:",
            font=('Helvetica', 10)
        ).pack(side='left')
        
        self.status_label = tk.Label(
            status_frame,
            text="AKTYWNY",
            font=('Helvetica', 10, 'bold'),
            fg='#27ae60'
        )
        self.status_label.pack(side='left', padx=5)
        
        # Błąd
        error_frame = tk.Frame(data_frame)
        error_frame.pack(fill='x', pady=5)
        
        tk.Label(
            error_frame,
            text="Błąd:",
            font=('Helvetica', 10)
        ).pack(side='left')
        
        self.error_label = tk.Label(
            error_frame,
            text="Brak",
            font=('Helvetica', 10),
            fg='#27ae60'
        )
        self.error_label.pack(side='left', padx=5)
        
        # Ostatnia aktualizacja
        tk.Label(
            data_frame,
            text="Ostatnia aktualizacja:",
            font=('Helvetica', 9)
        ).pack(anchor='w', pady=10)
        
        self.update_label = tk.Label(
            data_frame,
            text="-",
            font=('Helvetica', 9),
            fg='#7f8c8d'
        )
        self.update_label.pack(anchor='w')
    
    def update_display(self) -> None:
        """Aktualizuje wyświetlane dane."""
        central_data = self.shared_memory.get_central_data()
        
        # Aktualizuj czas konsensusu
        consensus = central_data['consensus_time']
        time_str = self._format_time(consensus)
        self.consensus_label.config(text=time_str)
        self.timestamp_label.config(text=f"{consensus:.6f}")
        
        # Aktualizuj status
        if central_data['active']:
            self.status_label.config(text="AKTYWNY", fg='#27ae60')
        else:
            self.status_label.config(text="NIEAKTYWNY", fg='#e74c3c')
        
        # Aktualizuj błąd
        error_type = central_data['error_type']
        from shared_memory import ErrorType
        if error_type == ErrorType.NONE:
            self.error_label.config(text="Brak", fg='#27ae60')
        else:
            self.error_label.config(text=error_type.value.upper(), fg='#e74c3c')
        
        # Aktualizuj czas ostatniej aktualizacji
        last_update = central_data['last_update']
        if last_update > 0:
            update_str = self._format_time(last_update)
            self.update_label.config(text=update_str)
    
    def _format_time(self, timestamp: float) -> str:
        """Formatuje timestamp jako czytelny czas."""
        if timestamp <= 0:
            return "00:00:00.000"
        
        try:
            time_struct = time.localtime(timestamp)
            ms = int((timestamp % 1) * 1000)
            return time.strftime("%H:%M:%S", time_struct) + f".{ms:03d}"
        except (ValueError, OSError):
            return "00:00:00.000"


class MainWindow:
    """Główne okno aplikacji."""
    
    def __init__(self, shared_memory: SharedMemory, error_injector, 
                 server_manager, central_computer):
        self.shared_memory = shared_memory
        self.error_injector = error_injector
        self.server_manager = server_manager
        self.central_computer = central_computer
        
        self.root: Optional[tk.Tk] = None
        self.server_panels: list = []
        self.central_panel: Optional[CentralPanel] = None
        self.control_panel: Optional[ControlPanel] = None
        
        self._update_interval = 100  # ms
        self._running = True
    
    def create(self) -> tk.Tk:
        """Tworzy i konfiguruje główne okno."""
        self.root = tk.Tk()
        self.root.title("Symulacja Serwerów Czasu - System POB")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        
        # Konfiguracja stylu
        self._setup_styles()
        
        # Tworzenie layoutu
        self._create_layout()
        
        # Obsługa zamknięcia okna
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        return self.root
    
    def _setup_styles(self) -> None:
        """Konfiguruje style aplikacji."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Konfiguracja kolorów
        self.root.configure(bg='#ecf0f1')
    
    def _create_layout(self) -> None:
        """Tworzy główny layout okna."""
        # Główny kontener
        main_container = tk.Frame(self.root, bg='#ecf0f1')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tytuł
        title_frame = tk.Frame(main_container, bg='#2c3e50')
        title_frame.pack(fill='x', pady=10)
        
        title_label = tk.Label(
            title_frame,
            text="SYMULACJA SERWERÓW CZASU",
            font=('Helvetica', 18, 'bold'),
            fg='white',
            bg='#2c3e50',
            pady=10
        )
        title_label.pack()
        
        subtitle = tk.Label(
            title_frame,
            text="Topologia gwiazdy z 8 serwerami satelitarnymi i komputerem centralnym",
            font=('Helvetica', 10),
            fg='#bdc3c7',
            bg='#2c3e50'
        )
        subtitle.pack(pady=10)
        
        # Główny podział - 3 kolumny
        content_frame = tk.Frame(main_container, bg='#ecf0f1')
        content_frame.pack(fill='both', expand=True)
        
        # Konfiguracja grid
        content_frame.columnconfigure(0, weight=2)  # Serwery
        content_frame.columnconfigure(1, weight=1)  # Centralny
        content_frame.columnconfigure(2, weight=1)  # Sterowanie
        content_frame.rowconfigure(0, weight=1)
        
        # Lewa kolumna - serwery
        servers_frame = tk.LabelFrame(
            content_frame,
            text="Serwery Satelitarne",
            font=('Helvetica', 11, 'bold'),
            bg='#ecf0f1',
            fg='black'
        )
        servers_frame.grid(row=0, column=0, sticky='nsew', padx=5)
        
        self._create_server_panels(servers_frame)
        
        # Środkowa kolumna - komputer centralny
        central_frame = tk.Frame(content_frame, bg='#ecf0f1')
        central_frame.grid(row=0, column=1, sticky='nsew', padx=5)
        
        self.central_panel = CentralPanel(central_frame, self.shared_memory)
        self.central_panel.pack(fill='both', expand=True)
        
        # Prawa kolumna - panel sterowania
        control_frame = tk.LabelFrame(
            content_frame,
            text="Panel Sterowania",
            font=('Helvetica', 11, 'bold'),
            bg='#ecf0f1',
            fg='black'
        )
        control_frame.grid(row=0, column=2, sticky='nsew', padx=5)
        
        self.control_panel = ControlPanel(
            control_frame,
            self.shared_memory,
            self.error_injector,
            self.server_manager,
            self.central_computer
        )
        self.control_panel.pack(fill='both', expand=True)
        
        # Pasek statusu
        status_frame = tk.Frame(main_container, bg='#34495e', height=30)
        status_frame.pack(fill='x', pady=10)
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_frame,
            text="System uruchomiony",
            font=('Helvetica', 9),
            fg='white',
            bg='#34495e'
        )
        self.status_label.pack(side='left', padx=10, pady=5)
        
        self.time_label = tk.Label(
            status_frame,
            text="",
            font=('Helvetica', 9),
            fg='#bdc3c7',
            bg='#34495e'
        )
        self.time_label.pack(side='right', padx=10, pady=5)
    
    def _create_server_panels(self, parent: tk.Frame) -> None:
        """Tworzy panele dla wszystkich serwerów."""
        # Grid 2x4 dla 8 serwerów
        servers_container = tk.Frame(parent, bg='#ecf0f1')
        servers_container.pack(fill='both', expand=True, padx=5, pady=5)
        
        for i in range(4):
            servers_container.columnconfigure(i, weight=1)
        for i in range(2):
            servers_container.rowconfigure(i, weight=1)
        
        for i in range(SharedMemory.NUM_SERVERS):
            row = i // 4
            col = i % 4
            
            panel = ServerPanel(
                servers_container,
                i,
                self.shared_memory,
                self.error_injector
            )
            panel.grid(row=row, column=col, sticky='nsew', padx=3, pady=3)
            self.server_panels.append(panel)
    
    def start_update_loop(self) -> None:
        """Rozpoczyna pętlę aktualizacji GUI."""
        self._update_display()
    
    def _update_display(self) -> None:
        """Aktualizuje wszystkie wyświetlane dane."""
        if not self._running:
            return
        
        try:
            # Aktualizuj panele serwerów
            for panel in self.server_panels:
                panel.update_display()
            
            # Aktualizuj panel centralny
            if self.central_panel:
                self.central_panel.update_display()
            
            # Aktualizuj czas w pasku statusu
            current_time = time.strftime("%H:%M:%S")
            self.time_label.config(text=f"Czas systemowy: {current_time}")
            
            # Zaplanuj następną aktualizację
            if self._running and self.root:
                self.root.after(self._update_interval, self._update_display)
                
        except tk.TclError:
            # Okno zostało zamknięte
            self._running = False
    
    def _on_closing(self) -> None:
        """Obsługa zamknięcia okna."""
        self._running = False
        self.shared_memory.stop()
        
        if self.root:
            self.root.destroy()
    
    def run(self) -> None:
        """Uruchamia główną pętlę aplikacji."""
        if self.root:
            self.start_update_loop()
            self.root.mainloop()
    
    def set_status(self, message: str) -> None:
        """Ustawia wiadomość w pasku statusu."""
        if self.status_label:
            self.status_label.config(text=message)


# Update
