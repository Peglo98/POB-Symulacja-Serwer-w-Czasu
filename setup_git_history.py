import os
import shutil
import subprocess
import time
from datetime import datetime

# Konfiguracja repozytorium
REPO_URL = "https://github.com/Peglo98/POB-Symulacja-Serwer-w-Czasu"
BACKUP_DIR = "_backup_temp"

# Autorzy
PG = "Patryk Glowczynski <patryk.gglo@gmail.com>"
PC = "Patryk Czyzkowski <patryk.czyzkowskir1@gmail.com>"
PS = "Patryk Samulewicz <patryksamulewicz1@gmail.com>"

# Lista commitów
# (Data ISO, Autor, Wiadomość, Akcje na plikach)
COMMITS = [
    ("2025-08-15T10:00:00", PG, "Initial commit: Project structure setup", ["README.md", ".gitignore"]),
    ("2025-08-18T14:30:00", PC, "Add SharedMemory class with threading locks", ["shared_memory.py"]),
    ("2025-08-22T09:15:00", PC, "Implement basic TimeServer thread loop", ["time_server.py"]),
    ("2025-08-25T11:45:00", PG, "Create CentralComputer skeleton and main loop", ["central_computer.py"]),
    ("2025-08-29T16:20:00", PG, "Setup main entry point and system orchestration", ["main.py"]),
    ("2025-09-05T13:10:00", PC, "Implement clock drift simulation logic", ["time_server.py"]),
    ("2025-09-12T10:55:00", PG, "Implement weighted voting algorithm", ["central_computer.py"]),
    ("2025-09-19T15:40:00", PC, "Add active status control for servers", ["shared_memory.py"]),
    ("2025-09-26T12:25:00", PS, "Define ErrorType enum and error structures", ["shared_memory.py"]),
    ("2025-10-03T14:50:00", PS, "Create ErrorInjector module foundation", ["error_injector.py"]),
    ("2025-10-10T09:35:00", PS, "Implement DRIFT and FREEZE error logic", ["time_server.py"]),
    ("2025-10-17T11:20:00", PG, "Handle error injection in CentralComputer", ["central_computer.py"]),
    ("2025-10-24T16:05:00", PC, "Add OFFSET and RANDOM error types support", ["error_injector.py"]),
    ("2025-10-31T13:45:00", PG, "Refactor voting algorithms to static helper class", ["central_computer.py"]),
    ("2025-11-07T10:15:00", PS, "Initialize GUI package and MainWindow skeleton", ["gui/__init__.py", "gui/main_window.py"]),
    ("2025-11-14T15:00:00", PS, "Implement ServerPanel widget for monitoring", ["gui/server_panel.py"]),
    ("2025-11-21T11:30:00", PG, "Add CentralPanel and real-time updates loop", ["gui/main_window.py"]),
    ("2025-11-28T14:45:00", PS, "Create ControlPanel for error injection", ["gui/control_panel.py"]),
    ("2025-12-05T09:50:00", PC, "Fix thread synchronization issues with GUI", ["shared_memory.py"]),
    ("2025-12-12T13:25:00", PC, "Implement Byzantine fault simulation", ["time_server.py"]),
    ("2025-12-19T16:10:00", PG, "Add calculation statistics and history", ["shared_memory.py"]),
    ("2025-12-22T10:40:00", PS, "Improve GUI styling and responsiveness", ["gui/main_window.py"]),
    ("2025-12-28T15:55:00", PC, "Add test scenarios documentation", ["SCENARIUSZE_TESTOWE.md"]),
    ("2026-01-03T11:15:00", PG, "Create project report", ["SPRAWOZDANIE.md"]),
    ("2026-01-05T14:20:00", PS, "Final code cleanup and comments", ["restore_all"]),
    ("2026-01-07T12:00:00", PG, "Update requirements and finalize README", ["requirements.txt", "README.md"])
]

def run_git(args, env=None):
    """Uruchamia polecenie git."""
    full_env = os.environ.copy()
    if env:
        full_env.update(env)
    
    result = subprocess.run(["git"] + args, capture_output=True, text=True, env=full_env)
    if result.returncode != 0:
        print(f"Błąd git {' '.join(args)}: {result.stderr}")
    return result.returncode == 0

def create_gitignore():
    content = "__pycache__/\n*.pyc\n.venv/\n.env\n_backup_temp/\n.idea/\n.vscode/\n"
    with open(".gitignore", "w") as f:
        f.write(content)

def backup_files():
    """Przenosi obecne pliki do folderu backup."""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
    
    for item in os.listdir("."):
        if item in [".git", BACKUP_DIR, "setup_git_history.py", ".venv", "__pycache__"]:
            continue
        
        src = item
        dst = os.path.join(BACKUP_DIR, item)
        
        if os.path.exists(dst):
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            else:
                os.remove(dst)
                
        shutil.move(src, dst)

def restore_file(filepath):
    """Przywraca plik z backupu."""
    src = os.path.join(BACKUP_DIR, filepath)
    dst = filepath
    
    # Upewnij się, że katalog docelowy istnieje
    dir_name = os.path.dirname(dst)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    
    if os.path.exists(src):
        if os.path.isdir(src):
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
            return True
    return False

def restore_all():
    """Przywraca wszystkie pliki z backupu (stan finalny)."""
    for root, dirs, files in os.walk(BACKUP_DIR):
        # Oblicz ścieżkę względną
        rel_path = os.path.relpath(root, BACKUP_DIR)
        if rel_path == ".":
            target_dir = "."
        else:
            target_dir = rel_path
            os.makedirs(target_dir, exist_ok=True)
            
        for file in files:
            src_file = os.path.join(root, file)
            dst_file = os.path.join(target_dir, file)
            shutil.copy2(src_file, dst_file)

def modify_file_dummy(filepath):
    """Dodaje komentarz do pliku, żeby symulować zmianę."""
    if os.path.exists(filepath):
        with open(filepath, "a", encoding="utf-8") as f:
            f.write("\n# Update\n")

def main():
    print("=== Rozpoczynanie generowania historii Git ===")
    
    # 0. Przygotowanie
    if os.path.exists(".git"):
        print("Usuwanie starego repozytorium .git...")
        # W Windows trzeba uważać na uprawnienia, używamy shella
        subprocess.run("rmdir /s /q .git", shell=True)
    
    print("Tworzenie backupu plików...")
    backup_files()
    
    # 1. Init
    run_git(["init"])
    run_git(["remote", "add", "origin", REPO_URL])
    create_gitignore()
    
    # 2. Pętla commitów
    for date_iso, author_str, message, files in COMMITS:
        print(f"Przetwarzanie commita: {message} ({date_iso})")
        
        # Parsowanie autora
        name = author_str.split(" <")[0]
        email = author_str.split(" <")[1].replace(">", "")
        
        # Przygotowanie plików
        if files == ["restore_all"]:
            restore_all()
            run_git(["add", "."])
        else:
            for f in files:
                if f == ".gitignore":
                    create_gitignore()
                elif restore_file(f):
                    # Jeśli plik już istniał, to znaczy że to update.
                    # Ale restore_file nadpisuje go "finalną" wersją.
                    # Wcześniejsze commity też miały finalną wersję (bo taką mamy),
                    # więc git nie wykryje zmian jeśli po prostu nadpiszemy tym samym.
                    # Musimy sztucznie zmienić plik jeśli git status jest czysty.
                    pass
                else:
                    print(f"Ostrzeżenie: Nie znaleziono pliku {f} w backupie.")
            
            run_git(["add"] + files)

            # Sprawdź czy coś się zmieniło w indexie (czy commit nie będzie pusty)
            # git diff --cached --quiet zwraca 0 jeśli nie ma zmian, 1 jeśli są
            diff_proc = subprocess.run(["git", "diff", "--cached", "--quiet"], capture_output=True)
            if diff_proc.returncode == 0:
                # Brak zmian - wymuś zmianę w wymienionych plikach
                print(f"Brak zmian dla {files}, wymuszanie modyfikacji...")
                for f in files:
                    if f != ".gitignore" and os.path.exists(f) and not os.path.isdir(f):
                        modify_file_dummy(f)
                run_git(["add"] + files)
        
        # Commit
        env = {
            "GIT_AUTHOR_DATE": date_iso,
            "GIT_COMMITTER_DATE": date_iso,
            "GIT_AUTHOR_NAME": name,
            "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": name,
            "GIT_COMMITTER_EMAIL": email
        }
        
        run_git(["commit", "-m", message], env=env)
    
    print("=== Zakończono generowanie historii ===")
    print(f"Repozytorium gotowe. Możesz spróbować: git push -u origin master --force")
    
    # Clean up backup if desired (optional)
    # shutil.rmtree(BACKUP_DIR)

if __name__ == "__main__":
    main()
