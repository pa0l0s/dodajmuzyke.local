import os
import tempfile
from pathlib import Path

# app.worker tworzy bazę już przy imporcie, więc ścieżki muszą być ustawione
# przed załadowaniem testów. Domyślne /downloads i /music to dane produkcyjne.
_root = Path(tempfile.mkdtemp(prefix="dodajmuzyke-tests-"))
os.environ["DODAJMUZYKE_MUSIC_DIR"] = str(_root / "music")
os.environ["DODAJMUZYKE_WORK_DIR"] = str(_root / "downloads")
os.environ["DODAJMUZYKE_DATABASE_PATH"] = str(_root / "downloads" / "dodajmuzyke.sqlite3")
