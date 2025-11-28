"""
Panel sterowania systemem - wstrzykiwanie błędów, ustawianie wag, wprowadzanie wartości.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time

from shared_memory import SharedMemory, ErrorType
from error_injector import ErrorInjector


class ControlPanel(tk.Frame):
    """Panel sterowania systemem."""
    
    def __init__(self, parent, shared_memory: SharedMemory,
                 error_injector: ErrorInjector, server_manager, central_computer):
        super().__init__(parent, bg='#ecf0f1')
        self.shared_memory = shared_memory
        self.error_injector = error_injector
        self.server_manager = server_manager
        self.central_computer = central_computer
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Konfiguruje interfejs panelu sterowania."""
        # Notebook z zakładkami
        notebook = ttk.Notebook(self)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Zakładka 1: Wstrzykiwanie błędów
        error_tab = tk.Frame(notebook, bg='#ecf0f1')
        notebook.add(error_tab, text="Błędy")
        self._create_error_tab(error_tab)
        
        # Zakładka 2: Wagi serwerów
        weight_tab = tk.Frame(notebook, bg='#ecf0f1')
        notebook.add(weight_tab, text="Wagi")
        self._create_weight_tab(weight_tab)
        
        # Zakładka 3: Ustawienia czasów
        time_tab = tk.Frame(notebook, bg='#ecf0f1')
        notebook.add(time_tab, text="Czasy")
        self._create_time_tab(time_tab)
        
        # Zakładka 4: Kontrola systemu
        control_tab = tk.Frame(notebook, bg='#ecf0f1')
        notebook.add(control_tab, text="System")
        self._create_control_tab(control_tab)
    
    def _create_error_tab(self, parent: tk.Frame) -> None:
        """Tworzy zakładkę wstrzykiwania błędów."""
        # Wybór elementu
        target_frame = tk.LabelFrame(parent, text="Cel", bg='#ecf0f1', fg='black')
        target_frame.pack(fill='x', padx=5, pady=5)
        
        tk.Label(
            target_frame,
            text="Element:",
            bg='#ecf0f1',
            fg='black'
        ).pack(side='left', padx=5)
        
        self.target_var = tk.StringVar(value="Serwer 1")
        targets = ["Serwer " + str(i+1) for i in range(8)] + ["Centralny"]
        self.target_combo = ttk.Combobox(
            target_frame,
            textvariable=self.target_var,
            values=targets,
            state='readonly',
            width=15
        )
        self.target_combo.pack(side='left', padx=5, pady=5)
        
        # Wybór typu błędu
        error_frame = tk.LabelFrame(parent, text="Typ błędu", bg='#ecf0f1', fg='black')
        error_frame.pack(fill='x', padx=5, pady=5)
        
        self.error_type_var = tk.StringVar(value="drift")
        
        error_types = [
            ("Dryf zegara", "drift"),
            ("Zamrożenie", "freeze"),
            ("Losowe wartości", "random"),
            ("Stałe przesunięcie", "offset"),
            ("Błąd bizantyjski", "byzantine")
        ]
        
        for i, (text, value) in enumerate(error_types):
            rb = tk.Radiobutton(
                error_frame,
                text=text,
                variable=self.error_type_var,
                value=value,
                bg='#ecf0f1',
                fg='black',
                selectcolor='white',
                command=self._on_error_type_change
            )
            rb.pack(anchor='w', padx=10)
        
        # Parametry błędu
        params_frame = tk.LabelFrame(parent, text="Parametry", bg='#ecf0f1', fg='black')
        params_frame.pack(fill='x', padx=5, pady=5)
        
        # Parametr 1 (mnożnik/zakres/offset)
        param1_frame = tk.Frame(params_frame, bg='#ecf0f1')
        param1_frame.pack(fill='x', padx=5, pady=2)
        
        self.param1_label = tk.Label(
            param1_frame,
            text="Mnożnik:",
            bg='#ecf0f1',
            fg='black',
            width=15,
            anchor='w'
        )
        self.param1_label.pack(side='left')
        
        self.param1_var = tk.StringVar(value="10.0")
        self.param1_entry = tk.Entry(param1_frame, textvariable=self.param1_var, width=10)
        self.param1_entry.pack(side='left', padx=5)
        
        # Parametr 2 (prawdopodobieństwo dla Byzantine)
        param2_frame = tk.Frame(params_frame, bg='#ecf0f1')
        param2_frame.pack(fill='x', padx=5, pady=2)
        
        self.param2_label = tk.Label(
            param2_frame,
            text="Prawdopodobieństwo:",
            bg='#ecf0f1',
            fg='black',
            width=15,
            anchor='w'
        )
        self.param2_label.pack(side='left')
        
        self.param2_var = tk.StringVar(value="0.5")
        self.param2_entry = tk.Entry(param2_frame, textvariable=self.param2_var, width=10)
        self.param2_entry.pack(side='left', padx=5)
        
        # Przyciski akcji
        action_frame = tk.Frame(parent, bg='#ecf0f1')
        action_frame.pack(fill='x', padx=5, pady=10)
        
        inject_btn = tk.Button(
            action_frame,
            text="Wstrzyknij błąd",
            command=self._inject_error,
            bg='#c0392b',
            fg='black',
            font=('Helvetica', 9, 'bold'),
            activebackground='#e74c3c',
            activeforeground='black'
        )
        inject_btn.pack(side='left', padx=5)
        
        clear_btn = tk.Button(
            action_frame,
            text="Usuń błąd",
            command=self._clear_error,
            bg='#1e8449',
            fg='black',
            font=('Helvetica', 9, 'bold'),
            activebackground='#27ae60',
            activeforeground='black'
        )
        clear_btn.pack(side='left', padx=5)
        
        clear_all_btn = tk.Button(
            action_frame,
            text="Usuń wszystkie",
            command=self._clear_all_errors,
            bg='#2980b9',
            fg='black',
            font=('Helvetica', 9),
            activebackground='#3498db',
            activeforeground='black'
        )
        clear_all_btn.pack(side='left', padx=5)
        
        # Inicjalizuj widoczność parametrów
        self._on_error_type_change()
    
    def _create_weight_tab(self, parent: tk.Frame) -> None:
        """Tworzy zakładkę ustawiania wag."""
        info_label = tk.Label(
            parent,
            text="Ustaw wagi dla każdego serwera (0.0 - 10.0)",
            bg='#ecf0f1',
            fg='black',
            font=('Helvetica', 9)
        )
        info_label.pack(pady=5)
        
        # Suwaki dla każdego serwera
        self.weight_scales = []
        self.weight_labels = []
        
        for i in range(SharedMemory.NUM_SERVERS):
            frame = tk.Frame(parent, bg='#ecf0f1')
            frame.pack(fill='x', padx=10, pady=2)
            
            label = tk.Label(
                frame,
                text=f"S{i+1}:",
                bg='#ecf0f1',
                fg='black',
                width=3
            )
            label.pack(side='left')
            
            scale = tk.Scale(
                frame,
                from_=0.0,
                to=10.0,
                resolution=0.1,
                orient='horizontal',
                length=150,
                bg='#ecf0f1',
                fg='black',
                highlightthickness=0,
                command=lambda val, idx=i: self._on_weight_change(idx, val)
            )
            scale.set(1.0)
            scale.pack(side='left', padx=5)
            self.weight_scales.append(scale)
            
            value_label = tk.Label(
                frame,
                text="1.0",
                bg='#ecf0f1',
                fg='black',
                width=5
            )
            value_label.pack(side='left')
            self.weight_labels.append(value_label)
        
        # Przycisk resetowania wag
        reset_frame = tk.Frame(parent, bg='#ecf0f1')
        reset_frame.pack(fill='x', padx=10, pady=10)
        
        reset_btn = tk.Button(
            reset_frame,
            text="Resetuj wszystkie wagi do 1.0",
            command=self._reset_weights,
            bg='#2980b9',
            fg='black',
            activebackground='#3498db',
            activeforeground='black'
        )
        reset_btn.pack()
    
    def _create_time_tab(self, parent: tk.Frame) -> None:
        """Tworzy zakładkę ustawiania czasów."""
        info_label = tk.Label(
            parent,
            text="Wprowadź nowe wartości czasu dla serwerów",
            bg='#ecf0f1',
            fg='black',
            font=('Helvetica', 9)
        )
        info_label.pack(pady=5)
        
        # Wybór serwera
        server_frame = tk.Frame(parent, bg='#ecf0f1')
        server_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(
            server_frame,
            text="Serwer:",
            bg='#ecf0f1',
            fg='black'
        ).pack(side='left')
        
        self.time_server_var = tk.StringVar(value="Serwer 1")
        servers = ["Serwer " + str(i+1) for i in range(8)]
        self.time_server_combo = ttk.Combobox(
            server_frame,
            textvariable=self.time_server_var,
            values=servers,
            state='readonly',
            width=15
        )
        self.time_server_combo.pack(side='left', padx=5)
        
        # Wprowadzenie czasu
        time_frame = tk.LabelFrame(parent, text="Nowa wartość czasu", bg='#ecf0f1', fg='black')
        time_frame.pack(fill='x', padx=10, pady=5)
        
        # Offset w sekundach
        offset_frame = tk.Frame(time_frame, bg='#ecf0f1')
        offset_frame.pack(fill='x', padx=5, pady=5)
        
        tk.Label(
            offset_frame,
            text="Offset (sekundy):",
            bg='#ecf0f1',
            fg='black'
        ).pack(side='left')
        
        self.time_offset_var = tk.StringVar(value="0")
        tk.Entry(
            offset_frame,
            textvariable=self.time_offset_var,
            width=10
        ).pack(side='left', padx=5)
        
        # Przyciski akcji
        action_frame = tk.Frame(parent, bg='#ecf0f1')
        action_frame.pack(fill='x', padx=10, pady=10)
        
        set_btn = tk.Button(
            action_frame,
            text="Ustaw czas",
            command=self._set_server_time,
            bg='#1e8449',
            fg='black',
            activebackground='#27ae60',
            activeforeground='black'
        )
        set_btn.pack(side='left', padx=5)
        
        sync_btn = tk.Button(
            action_frame,
            text="Synchronizuj wszystkie",
            command=self._sync_all_times,
            bg='#2980b9',
            fg='black',
            activebackground='#3498db',
            activeforeground='black'
        )
        sync_btn.pack(side='left', padx=5)
    
    def _create_control_tab(self, parent: tk.Frame) -> None:
        """Tworzy zakładkę kontroli systemu."""
        # Status serwerów
        status_frame = tk.LabelFrame(parent, text="Status serwerów", bg='#ecf0f1', fg='black')
        status_frame.pack(fill='x', padx=5, pady=5)
        
        self.server_toggles = []
        
        for i in range(SharedMemory.NUM_SERVERS):
            var = tk.BooleanVar(value=True)
            cb = tk.Checkbutton(
                status_frame,
                text=f"Serwer {i+1}",
                variable=var,
                bg='#ecf0f1',
                fg='black',
                selectcolor='white',
                command=lambda idx=i, v=var: self._toggle_server(idx, v)
            )
            cb.pack(anchor='w', padx=10)
            self.server_toggles.append(var)
        
        # Separator
        ttk.Separator(parent, orient='horizontal').pack(fill='x', padx=5, pady=10)
        
        # Status centralnego
        central_frame = tk.LabelFrame(parent, text="Komputer centralny", bg='#ecf0f1', fg='black')
        central_frame.pack(fill='x', padx=5, pady=5)
        
        self.central_toggle = tk.BooleanVar(value=True)
        tk.Checkbutton(
            central_frame,
            text="Aktywny",
            variable=self.central_toggle,
            bg='#ecf0f1',
            fg='black',
            selectcolor='white',
            command=self._toggle_central
        ).pack(anchor='w', padx=10)
        
        # Przyciski kontroli systemu
        control_frame = tk.Frame(parent, bg='#ecf0f1')
        control_frame.pack(fill='x', padx=5, pady=10)
        
        reset_btn = tk.Button(
            control_frame,
            text="Reset systemu",
            command=self._reset_system,
            bg='#c0392b',
            fg='black',
            font=('Helvetica', 9, 'bold'),
            activebackground='#e74c3c',
            activeforeground='black'
        )
        reset_btn.pack(pady=5, fill='x', padx=10)
    
    def _on_error_type_change(self) -> None:
        """Obsługa zmiany typu błędu."""
        error_type = self.error_type_var.get()
        
        # Konfiguruj widoczność i etykiety parametrów
        if error_type == "drift":
            self.param1_label.config(text="Mnożnik:")
            self.param1_var.set("10.0")
            self.param1_entry.config(state='normal')
            self.param2_label.pack_forget()
            self.param2_entry.master.pack_forget()
        elif error_type == "freeze":
            self.param1_entry.master.pack_forget()
            self.param2_entry.master.pack_forget()
        elif error_type == "random":
            self.param1_label.config(text="Zakres:")
            self.param1_var.set("100.0")
            self.param1_entry.config(state='normal')
            self.param1_entry.master.pack(fill='x', padx=5, pady=2)
            self.param2_entry.master.pack_forget()
        elif error_type == "offset":
            self.param1_label.config(text="Przesunięcie (s):")
            self.param1_var.set("60.0")
            self.param1_entry.config(state='normal')
            self.param1_entry.master.pack(fill='x', padx=5, pady=2)
            self.param2_entry.master.pack_forget()
        elif error_type == "byzantine":
            self.param1_label.config(text="Odchylenie:")
            self.param1_var.set("50.0")
            self.param1_entry.config(state='normal')
            self.param1_entry.master.pack(fill='x', padx=5, pady=2)
            self.param2_label.config(text="Prawdop. (0-1):")
            self.param2_var.set("0.5")
            self.param2_entry.master.pack(fill='x', padx=5, pady=2)
    
    def _inject_error(self) -> None:
        """Wstrzykuje błąd do wybranego elementu."""
        target = self.target_var.get()
        error_type_str = self.error_type_var.get()
        
        # Konwertuj typ błędu
        error_type_map = {
            "drift": ErrorType.DRIFT,
            "freeze": ErrorType.FREEZE,
            "random": ErrorType.RANDOM,
            "offset": ErrorType.OFFSET,
            "byzantine": ErrorType.BYZANTINE
        }
        error_type = error_type_map.get(error_type_str, ErrorType.NONE)
        
        # Przygotuj parametry
        params = {}
        try:
            if error_type == ErrorType.DRIFT:
                params['multiplier'] = float(self.param1_var.get())
            elif error_type == ErrorType.RANDOM:
                params['range'] = float(self.param1_var.get())
            elif error_type == ErrorType.OFFSET:
                params['offset'] = float(self.param1_var.get())
            elif error_type == ErrorType.BYZANTINE:
                params['deviation'] = float(self.param1_var.get())
                params['probability'] = float(self.param2_var.get())
        except ValueError:
            messagebox.showerror("Błąd", "Nieprawidłowe parametry!")
            return
        
        # Wstrzyknij błąd
        if target == "Centralny":
            self.error_injector.inject_central_error(error_type, params)
        else:
            server_id = int(target.split()[1]) - 1
            self.error_injector.inject_server_error(server_id, error_type, params)
        
        messagebox.showinfo("Sukces", f"Błąd '{error_type_str}' wstrzyknięty do: {target}")
    
    def _clear_error(self) -> None:
        """Usuwa błąd z wybranego elementu."""
        target = self.target_var.get()
        
        if target == "Centralny":
            self.error_injector.clear_central_error()
        else:
            server_id = int(target.split()[1]) - 1
            self.error_injector.clear_server_error(server_id)
        
        messagebox.showinfo("Sukces", f"Błąd usunięty z: {target}")
    
    def _clear_all_errors(self) -> None:
        """Usuwa wszystkie błędy z systemu."""
        self.error_injector.clear_all_errors()
        messagebox.showinfo("Sukces", "Wszystkie błędy zostały usunięte")
    
    def _on_weight_change(self, server_id: int, value: str) -> None:
        """Obsługa zmiany wagi serwera."""
        try:
            weight = float(value)
            self.shared_memory.set_server_weight(server_id, weight)
            self.weight_labels[server_id].config(text=f"{weight:.1f}")
        except ValueError:
            pass
    
    def _reset_weights(self) -> None:
        """Resetuje wszystkie wagi do 1.0."""
        for i in range(SharedMemory.NUM_SERVERS):
            self.weight_scales[i].set(1.0)
            self.shared_memory.set_server_weight(i, 1.0)
    
    def _set_server_time(self) -> None:
        """Ustawia czas dla wybranego serwera."""
        try:
            server_str = self.time_server_var.get()
            server_id = int(server_str.split()[1]) - 1
            offset = float(self.time_offset_var.get())
            
            new_time = time.time() + offset
            self.server_manager.set_server_time(server_id, new_time)
            
            messagebox.showinfo("Sukces", f"Czas serwera {server_id + 1} ustawiony")
        except ValueError:
            messagebox.showerror("Błąd", "Nieprawidłowa wartość offsetu!")
    
    def _sync_all_times(self) -> None:
        """Synchronizuje czasy wszystkich serwerów."""
        current_time = time.time()
        self.server_manager.reset_all_times(current_time)
        messagebox.showinfo("Sukces", "Wszystkie serwery zsynchronizowane")
    
    def _toggle_server(self, server_id: int, var: tk.BooleanVar) -> None:
        """Włącza/wyłącza serwer."""
        self.shared_memory.set_server_active(server_id, var.get())
    
    def _toggle_central(self) -> None:
        """Włącza/wyłącza komputer centralny."""
        self.shared_memory.set_central_active(self.central_toggle.get())
    
    def _reset_system(self) -> None:
        """Resetuje cały system."""
        if messagebox.askyesno("Potwierdzenie", "Czy na pewno chcesz zresetować system?"):
            self.shared_memory.reset()
            
            # Reset GUI
            for var in self.server_toggles:
                var.set(True)
            self.central_toggle.set(True)
            self._reset_weights()
            
            # Synchronizuj czasy
            self.server_manager.reset_all_times(time.time())
            
            messagebox.showinfo("Sukces", "System został zresetowany")

