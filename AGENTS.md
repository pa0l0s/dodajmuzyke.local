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
Dependabot (codziennie) -> PR z nowym yt-dlp -> testy -> automerge -> obraz na GHCR -> webhook Portainera
```

| Plik | Rola |
| --- | --- |
| `.github/dependabot.yml` | Codziennie szuka nowego `yt-dlp`; pomija wydania młodsze niż 2 dni. |
| `.github/workflows/tests.yml` | Testy, wywoływane przez oba pozostałe workflow. |
| `.github/workflows/pull-request.yml` | Testuje każdy PR. Scala tylko PR-y Dependabota z samym `yt-dlp`. |
| `.github/workflows/docker-publish.yml` | Po pushu do `main` testuje, buduje, publikuje obraz `latest` i `sha-*`, a potem wdraża go. |

- Każdy push do `main` publikuje publiczny obraz `latest` i wdraża go na produkcję.
- Merge wykonany przez `GITHUB_TOKEN` nie uruchamia workflow `on: push`. Dlatego `pull-request.yml`
  jawnie wywołuje `docker-publish.yml` przez `gh workflow run`. Nie usuwaj tego kroku.
- Nie wpisuj w testach konkretnej wersji `yt-dlp`, bo zablokuje to każdy PR Dependabota.
- `bgutil-ytdlp-pot-provider` w `requirements.txt` i tag obrazu `bgutil-provider` w `docker-compose.yml`
  muszą mieć tę samą wersję. Podbijaj je razem, ręcznie, i zaktualizuj też stack w Portainerze.

## Deploy

Produkcja działa jako stack `dodajmuzyke` w Portainerze Business Edition, utworzony w edytorze WWW (nie z Gita).
Zadanie `deploy` w `docker-publish.yml` wywołuje webhook stacka, a Portainer pobiera obraz `latest`
i odtwarza kontener.

- URL webhooka jest w sekrecie GitHub Actions `PORTAINER_WEBHOOK_URL`. Bez niego deploy jest pomijany
  z ostrzeżeniem w logu. Nowy URL: Portainer -> Stacks -> dodajmuzyke -> Editor -> Webhooks.
- `docker-compose.yml` z repozytorium to przykład i **nie jest** wdrażany automatycznie. Zmiany portów,
  wolumenów, zmiennych lub obrazu `bgutil-provider` trzeba wprowadzić także w edytorze stacka.
- Deploy odtwarza kontener i może przerwać trwające pobieranie.
- Webhook odpowiada od razu (204), a wdrożenie trwa w tle. Job `deploy` czeka, aż `/healthz` zwróci
  w polu `revision` wdrażany commit, i kończy się błędem, jeśli to nie nastąpi w ok. 5 minut.
- Usługa `dodajmuzyke` w stacku musi mieć `pull_policy: always`. Bez tego webhook zgłaszał sukces,
  ale zostawiał stary obraz.
- Deploy ręczny: Portainer -> stack -> Update the stack z opcją re-pull image.
- Wycofanie: ustaw w stacku tag `sha-<commit>` zamiast `latest`, a po naprawie przywróć `latest`.

## Gdy pobieranie z YouTube przestaje działać

1. `Error solving ... challenge requests` albo `Only images are available`: najczęściej za stary `yt-dlp`.
   Porównaj wersję w kontenerze z PyPI i sprawdź, czy PR Dependabota nie utknął na testach.
2. Pilna aktualizacja: podbij wersję w `requirements.txt` i wypchnij do `main`, bez czekania na Dependabota.
3. Nie ograniczaj klienta YouTube do samego `mweb`. W grudniu 2026 dawał tylko format 18
   (dźwięk ok. 44 kb/s), a `default,mweb` daje Opus ok. 135 kb/s.

## Sekrety

Repozytorium jest publiczne. Nie commituj tokenów, kluczy ani pliku `.env`.
