import json
from pathlib import Path
from urllib.parse import quote


def song_url(base_url: str, music_dir: Path, result_path: str | None) -> str | None:
    """Link do listy utworów Navidrome zawężonej do jednego pliku.

    Navidrome musi używać tego samego katalogu muzyki, bo filtr `path`
    porównuje ścieżkę względem jego korzenia.
    """
    if not base_url or not result_path:
        return None
    path = Path(result_path)
    if not path.is_relative_to(music_dir) or not path.is_file():
        return None
    song_filter = json.dumps({"path": path.relative_to(music_dir).as_posix()}, ensure_ascii=False)
    return f"{base_url.rstrip('/')}/app/#/song?filter={quote(song_filter, safe='')}"
