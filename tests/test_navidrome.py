import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from app.core.navidrome import song_url


def test_song_url_selects_exact_file_relative_to_library(tmp_path: Path):
    song = tmp_path / "Lej Mi Pół" / "A & B (2026)" / '00 - 100% "x" #1?.mp3'
    song.parent.mkdir(parents=True)
    song.touch()
    url = song_url("https://navidrome.example/", tmp_path, str(song))
    assert url.startswith("https://navidrome.example/app/#/song?filter=")
    query = urlsplit(urlsplit(url).fragment).query
    assert json.loads(parse_qs(query)["filter"][0]) == {"path": 'Lej Mi Pół/A & B (2026)/00 - 100% "x" #1?.mp3'}


def test_song_url_is_hidden_without_config_or_playable_file(tmp_path: Path):
    song = tmp_path / "music" / "a.mp3"
    song.parent.mkdir()
    song.touch()
    outside = tmp_path / "b.mp3"
    outside.touch()
    assert song_url("", song.parent, str(song)) is None
    assert song_url("https://n", song.parent, None) is None
    assert song_url("https://n", song.parent, str(outside)) is None
    assert song_url("https://n", song.parent, str(song.parent / "usunięty.mp3")) is None
