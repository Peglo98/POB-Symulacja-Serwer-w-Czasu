"""
Panel wizualizacji pojedynczego serwera czasu.
"""

import tkinter as tk
from tkinter import ttk
import time

from shared_memory import SharedMemory, ErrorType
from error_injector import ErrorInjector


class ServerPanel(tk.Frame):
    """Panel wyświetlający dane pojedynczego serwera czasu."""
    
    # Kolory dla różnych stanów
    COLORS = {
        'active': '#27ae60',      # Zielony
        'inactive': '#95a5a6',    # Szary
        'error': '#e74c3c',       # Czerwony
        'warning': '#f39c12',     # Pomarańczowy
        'bg_normal': '#ffffff',
        'bg_error': '#fadbd8',
        'bg_inactive': '#ebedef'
    }
    
    def __init__(self, parent, server_id: int, shared_memory: SharedMemory,
                 error_injector: ErrorInjector):
        super().__init__(parent, relief=tk.RAISED, borderwidth=2)
        self.server_id = server_id
        self.shared_memory = shared_memory
        self.error_injector = error_injector
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Konfiguruje interfejs panelu."""
        self.configure(bg=self.COLORS['bg_normal'])
        
        # Nagłówek z ID serwera
        header_frame = tk.Frame(self, bg='#3498db')
        header_frame.pack(fill='x')
        
        self.header_label = tk.Label(
            header_frame,
            text=f"Serwer {self.server_id + 1}",
            font=('Helvetica', 10, 'bold'),
            fg='white',
            bg='#3498db',
            pady=5
        )
        self.header_label.pack()
        
        # Kontener na dane
        data_frame = tk.Frame(self, bg=self.COLORS['bg_normal'])
        data_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Czas lokalny
        tk.Label(
            data_frame,
            text="Czas:",
            font=('Helvetica', 8),
            bg=self.COLORS['bg_normal'],
            anchor='w'
        ).pack(fill='x')
        
        self.time_label = tk.Label(
            data_frame,
            text="00:00:00.000",
            font=('Courier', 11, 'bold'),
            fg=self.COLORS['active'],
            bg=self.COLORS['bg_normal']
        )
        self.time_label.pack(pady=2)
        
        # Timestamp
        self.timestamp_label = tk.Label(
            data_frame,
            text="0.000",
            font=('Courier', 7),
            fg='#7f8c8d',
            bg=self.COLORS['bg_normal']
        )
        self.timestamp_label.pack()
        
        # Separator
        ttk.Separator(data_frame, orient='horizontal').pack(fill='x', pady=5)
        
        # Status
        status_frame = tk.Frame(data_frame, bg=self.COLORS['bg_normal'])
        status_frame.pack(fill='x')
        
        tk.Label(
            status_frame,
            text="Status:",
            font=('Helvetica', 8),
            bg=self.COLORS['bg_normal']
        ).pack(side='left')
        
        self.status_indicator = tk.Canvas(
            status_frame,
            width=12,
            height=12,
            bg=self.COLORS['bg_normal'],
            highlightthickness=0
        )
        self.status_indicator.pack(side='left', padx=5)
        self._draw_status_indicator(True)
        
        self.status_text = tk.Label(
            status_frame,
            text="OK",
            font=('Helvetica', 8, 'bold'),
            fg=self.COLORS['active'],
            bg=self.COLORS['bg_normal']
        )
        self.status_text.pack(side='left')
        
        # Waga
        weight_frame = tk.Frame(data_frame, bg=self.COLORS['bg_normal'])
        weight_frame.pack(fill='x', pady=2)
        
        tk.Label(
            weight_frame,
            text="Waga:",
            font=('Helvetica', 8),
            bg=self.COLORS['bg_normal']
        ).pack(side='left')
        
        self.weight_label = tk.Label(
            weight_frame,
            text="1.0",
            font=('Helvetica', 8, 'bold'),
            fg='#2c3e50',
            bg=self.COLORS['bg_normal']
        )
        self.weight_label.pack(side='left', padx=5)
        
        # Dryf
        drift_frame = tk.Frame(data_frame, bg=self.COLORS['bg_normal'])
        drift_frame.pack(fill='x', pady=2)
        
        tk.Label(
            drift_frame,
            text="Dryf:",
            font=('Helvetica', 8),
            bg=self.COLORS['bg_normal']
        ).pack(side='left')
        
        self.drift_label = tk.Label(
            drift_frame,
            text="0.000",
            font=('Helvetica', 8),
            fg='#7f8c8d',
            bg=self.COLORS['bg_normal']
        )
        self.drift_label.pack(side='left', padx=5)
        
        # Błąd
        error_frame = tk.Frame(data_frame, bg=self.COLORS['bg_normal'])
        error_frame.pack(fill='x', pady=2)
        
        tk.Label(
            error_frame,
            text="Błąd:",
            font=('Helvetica', 8),
            bg=self.COLORS['bg_normal']
        ).pack(side='left')
        
        self.error_label = tk.Label(
            error_frame,
            text="Brak",
            font=('Helvetica', 8),
            fg=self.COLORS['active'],
            bg=self.COLORS['bg_normal']
        )
        self.error_label.pack(side='left', padx=5)
    
    def _draw_status_indicator(self, active: bool) -> None:
        """Rysuje wskaźnik statusu."""
        self.status_indicator.delete('all')
        color = self.COLORS['active'] if active else self.COLORS['inactive']
        self.status_indicator.create_oval(2, 2, 10, 10, fill=color, outline='')
    
    def update_display(self) -> None:
        """Aktualizuje wyświetlane dane serwera."""
        # Pobierz dane z pamięci dzielonej
        server_data = self.shared_memory.get_all_server_data()[self.server_id]
        
        # Aktualizuj czas
        server_time = server_data['time']
        time_str = self._format_time(server_time)
        self.time_label.config(text=time_str)
        self.timestamp_label.config(text=f"{server_time:.3f}")
        
        # Aktualizuj status
        is_active = server_data['active']
        self._update_status(is_active)
        
        # Aktualizuj wagę
        weight = server_data['weight']
        self.weight_label.config(text=f"{weight:.2f}")
        
        # Aktualizuj dryf
        drift = server_data['drift_rate']
        drift_str = f"{drift*1000:.3f} ms/s"
        drift_color = self.COLORS['active'] if abs(drift) < 0.001 else self.COLORS['warning']
        self.drift_label.config(text=drift_str, fg=drift_color)
        
        # Aktualizuj błąd
        error_type = server_data['error_type']
        self._update_error_display(error_type)
        
        # Aktualizuj kolor tła panelu
        self._update_background(is_active, error_type)
    
    def _update_status(self, is_active: bool) -> None:
        """Aktualizuje wyświetlanie statusu."""
        self._draw_status_indicator(is_active)
        if is_active:
            self.status_text.config(text="OK", fg=self.COLORS['active'])
        else:
            self.status_text.config(text="WYŁ", fg=self.COLORS['inactive'])
    
    def _update_error_display(self, error_type: ErrorType) -> None:
        """Aktualizuje wyświetlanie błędu."""
        if error_type == ErrorType.NONE:
            self.error_label.config(text="Brak", fg=self.COLORS['active'])
        else:
            error_name = ErrorInjector.get_error_name(error_type)
            self.error_label.config(text=error_name, fg=self.COLORS['error'])
    
    def _update_background(self, is_active: bool, error_type: ErrorType) -> None:
        """Aktualizuje kolor tła panelu."""
        if not is_active:
            bg_color = self.COLORS['bg_inactive']
            header_color = '#95a5a6'
        elif error_type != ErrorType.NONE:
            bg_color = self.COLORS['bg_error']
            header_color = '#e74c3c'
        else:
            bg_color = self.COLORS['bg_normal']
            header_color = '#3498db'
        
        # Aktualizuj kolory
        self.configure(bg=bg_color)
        self.header_label.master.configure(bg=header_color)
        self.header_label.configure(bg=header_color)
        
        # Aktualizuj wszystkie widgety w data_frame
        for widget in self.winfo_children():
            if isinstance(widget, tk.Frame) and widget != self.header_label.master:
                self._update_widget_bg(widget, bg_color)
    
    def _update_widget_bg(self, widget, bg_color: str) -> None:
        """Rekurencyjnie aktualizuje kolor tła widgetów."""
        try:
            widget.configure(bg=bg_color)
        except tk.TclError:
            pass
        
        for child in widget.winfo_children():
            if isinstance(child, (tk.Frame, tk.Label)):
                self._update_widget_bg(child, bg_color)
    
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

