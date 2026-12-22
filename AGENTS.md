# Instrukcja dla agentów i programistów

Aplikacja FastAPI (`app/main.py`) z workerem kolejki (`app/worker.py`), który pobiera audio przez `yt-dlp`.
Opis funkcji, API i konfiguracji: `README.md`.

## Testy

```bash
pip install -r requirements.txt
python -m pytest -q
```

Testy nie łączą się z YouTube. Zmiany w pobieraniu sprawdź dodatkowo na prawdziwym filmie, używając
argumentów z `youtube_download_args()` w `app/core/media.py`. Do konwersji MP3 potrzebny jest `ffmpeg`.

## Automatyzacja

```text
Dependabot (codziennie) -> PR z nowym yt-dlp -> testy -> automerge -> obraz na GHCR -> deploy (ręczny)
```

| Plik | Rola |
| --- | --- |
| `.github/dependabot.yml` | Codziennie szuka nowego `yt-dlp`; pomija wydania młodsze niż 2 dni. |
| `.github/workflows/tests.yml` | Testy, wywoływane przez oba pozostałe workflow. |
| `.github/workflows/pull-request.yml` | Testuje każdy PR. Scala tylko PR-y Dependabota z samym `yt-dlp`. |
| `.github/workflows/docker-publish.yml` | Po pushu do `main` testuje, buduje i publikuje obraz `latest` oraz `sha-*`. |

- Każdy push do `main` publikuje publiczny obraz `latest`.
- Merge wykonany przez `GITHUB_TOKEN` nie uruchamia workflow `on: push`. Dlatego `pull-request.yml`
  jawnie wywołuje `docker-publish.yml` przez `gh workflow run`. Nie usuwaj tego kroku.
- Nie wpisuj w testach konkretnej wersji `yt-dlp`, bo zablokuje to każdy PR Dependabota.
- `bgutil-ytdlp-pot-provider` w `requirements.txt` i tag obrazu `bgutil-provider` w `docker-compose.yml`
  muszą mieć tę samą wersję. Podbijaj je razem, ręcznie, i zaktualizuj też stack w Portainerze.

## Deploy

Produkcja działa jako stack w Portainerze. Po opublikowaniu obrazu trzeba zaktualizować stack
z ponownym pobraniem obrazu (re-pull image). Sprawdzenie wersji w kontenerze: `yt-dlp --version`.

## Gdy pobieranie z YouTube przestaje działać

1. `Error solving ... challenge requests` albo `Only images are available`: najczęściej za stary `yt-dlp`.
   Porównaj wersję w kontenerze z PyPI i sprawdź, czy PR Dependabota nie utknął na testach.
2. Pilna aktualizacja: podbij wersję w `requirements.txt` i wypchnij do `main`, bez czekania na Dependabota.
3. Nie ograniczaj klienta YouTube do samego `mweb`. W grudniu 2026 dawał tylko format 18
   (dźwięk ok. 44 kb/s), a `default,mweb` daje Opus ok. 135 kb/s.

## Sekrety

Repozytorium jest publiczne. Nie commituj tokenów, kluczy ani pliku `.env`.
