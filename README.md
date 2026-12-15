# Podstawy Programowania - Requirements File Format w pip

Ćwiczenia dotyczące pliku `requirements.txt` i specyfikatorów wersji (PEP 440) z przedmiotu Podstawy Programowania.

## Jak utworzyć własne repozytorium (fork)

Zanim rozpoczniesz rozwiązywanie zadania, musisz utworzyć własną kopię tego projektu na swoim koncie GitHub. Tym razem robisz to przez **fork**. Aby to zrobić, postępuj zgodnie z poniższymi krokami:

1. Upewnij się, że jesteś zalogowany na swoje konto GitHub.
2. Na stronie głównej tego repozytorium (w prawym górnym rogu) znajdź i kliknij przycisk **"Fork"**.
3. W formularzu tworzenia forka:
   * **Owner:** Wybierz swoje konto studenta.
   * **Repository name:** Nazwij swoje repozytorium zgodnie z następującym szablonem `grupa-nralbumu-Nazwisko-Imie-pip` (np. `INF-1-12-26-27Z-12345-Sikora-Mateusz-pip`).
   * **Copy the `main` branch only:** zostaw zaznaczone.
4. Kliknij przycisk **"Create fork"**.
5. GitHub utworzy na Twoim koncie kopię repozytorium **razem z historią commitów** i powiązaniem z oryginałem (pod nazwą zobaczysz `forked from ...`). Fork publicznego repozytorium jest publiczny.
6. W swoim forku wejdź w zakładkę **Actions** i kliknij **"I understand my workflows, go ahead and enable them"**. GitHub domyślnie wyłącza workflowy w forkach, a bez tego CI nie ruszy.
7. Otwórz terminal, sklonuj **swój fork** na dysk (`git clone <link-do-twojego-forka>`) i przejdź do instrukcji poniżej.

## Jaki jest cel

Program `src/main.py` korzysta z **11 bibliotek zewnętrznych** (`requests`, `pydantic`, `numpy`,
`pandas`, `rich`, `click`, `PyYAML`, `Jinja2`, `python-dateutil`, `tabulate`, `colorama`).
Twoim zadaniem jest przygotować plik **`requirements.txt`**, z którego `pip` zainstaluje
wszystkie te biblioteki. Każda z nich ma być opisana **innym specyfikatorem wersji**.

Testy w `tests/test_requirements.py` opisują, jak plik ma wyglądać. To one są specyfikacją.

Metoda pracy (TDD - Test Driven Development):

1. Kopiujesz szablon `requirements.txt.example` jako `requirements.txt`.
2. Czytasz komentarze w pliku. Każdy punkt mówi, **którego operatora** użyć i **w jaką wersję** mniej więcej celować (linie `hint:`).
3. Pod każdym komentarzem dopisujesz jedną linię z pakietem i specyfikatorem wersji.
4. Uruchamiasz testy i sprawdzasz, czy są zielone.
5. Powtarzasz, aż wszystkie testy przechodzą, a `pip install -r requirements.txt` instaluje wszystko bez błędów.

Potrzebujesz **Pythona 3.12, 3.13 lub 3.14** (na wszystkich trzech działa CI) oraz bibliotek `pytest` i `packaging` do uruchamiania testów.

## Struktura repozytorium

| Plik | Co zawiera |
|---|---|
| `requirements.txt.example` | szablon z opisem 11 punktów i podpowiedziami wersji |
| `requirements.txt` | **Twoje rozwiązanie** (tworzysz go sam) |
| `src/main.py` | program, który używa wszystkich 11 bibliotek |
| `tests/test_requirements.py` | testy sprawdzające Twój `requirements.txt` |
| `.github/workflows/requirements.yml` | CI uruchamiające testy i program |

## Operatory wersji (PEP 440)

| Operator | Znaczenie | Przykład |
|---|---|---|
| (brak) | dowolna wersja | `flask` |
| `==` | dokładnie ta wersja | `django==5.1.4` |
| `!=` | każda wersja oprócz tej | `scipy!=1.14.0` |
| `<=` | ta wersja lub starsza | `matplotlib<=3.9.2` |
| `>=` | ta wersja lub nowsza | `httpx>=0.27` |
| `<` | starsza niż ta wersja | `pytest<9` |
| `>` | nowsza niż ta wersja | `urllib3>2.0` |
| `~=` | wersja kompatybilna (`~=3.1` to `>=3.1, ==3.*`) | `Django~=5.1` |
| `===` | dosłowna równość napisów | `pytz===2024.2` |
| `==X.*` | dowolna wersja zaczynająca się od `X.` | `boto3==1.35.*` |
| `,` | łączenie kilku warunków (wszystkie muszą być spełnione) | `certifi>=2024,<2026` |

> Przykłady w tabeli celowo używają innych pakietów. Wersje w swoim pliku dobierz sam według
> podpowiedzi z `requirements.txt.example`.

Dostępne wersje pakietu sprawdzisz poleceniem:

```bash
pip index versions pandas
```

albo na stronie `https://pypi.org/project/<pakiet>/#history`.

Dokumentacja:

* https://pip.pypa.io/en/stable/reference/requirements-file-format/
* https://peps.python.org/pep-0440/

## Przygotowanie środowiska

Wszystkie komendy uruchamiaj **z głównego katalogu repozytorium**.

Utwórz i aktywuj wirtualne środowisko, żeby nie instalować bibliotek globalnie:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows
```

Zainstaluj narzędzia do testów:

```bash
pip install pytest packaging
```

## Jak uruchomić testy

### Wszystkie testy naraz

```bash
pytest -v tests
```

### Pojedynczy test

```bash
pytest -v tests/test_requirements.py::test_01_requests_no_operator
pytest -v tests/test_requirements.py::test_11_colorama_bounds
```

### Testy pasujące do nazwy

```bash
pytest -v tests -k colorama
```

Flaga `-v` (verbose) wypisuje nazwy testów. Bez niej zobaczysz tylko kropki.
Na końcu zawsze pojawi się podsumowanie:

```
25 passed in 0.05s
```

Jeśli test nie przechodzi, przeczytaj komunikat. Mówi, czego brakuje, np.:

```
AssertionError: Package 'requests' is missing from requirements.txt - add it.
```

## Jak sprawdzić, czy plik naprawdę działa

Testy sprawdzają tylko **składnię i operatory**. Na koniec zainstaluj biblioteki i uruchom program:

```bash
pip install -r requirements.txt
python src/main.py --name Jan
```

Jeśli `pip` zgłosi błąd (np. `No matching distribution found`), wybrana wersja nie istnieje
albo nie ma jej dla Twojej wersji Pythona. Popraw ją według podpowiedzi.

## Tryb pracy krok po kroku

1. Skopiuj szablon: `cp requirements.txt.example requirements.txt` (w Windows: `copy requirements.txt.example requirements.txt`).
2. Uruchom testy: `pytest -v tests`. Prawie wszystkie będą czerwone. To normalne.
3. Wybierz punkt (np. `# 1. requests`), przeczytaj komentarz i dopisz pod nim jedną linię.
4. Uruchom testy tego punktu (np. `pytest -v tests -k requests`).
5. Gdy są zielone, zrzuć pracę do Gita i wyślij na GitHub
   (np. `git add requirements.txt && git commit -m "Dodano requests bez specyfikatora wersji" && git push`).
   Rób tak po **każdym** zielonym punkcie.
   Lepiej wiele małych commitów niż jeden duży.
6. Powtarzaj dla kolejnych punktów, aż do `# 11. colorama`.
7. Na koniec puść całość testów (`pytest -v tests`), zainstaluj biblioteki i uruchom program.

## CI

Każdy push odpala automatycznie workflow GitHub Actions
(`.github/workflows/requirements.yml`) osobno dla Pythona 3.12, 3.13 i 3.14 (kontenery `python:3.X-slim`). Składa się z dwóch kroków:

1. **PEP 440 operators** - uruchamia testy `pytest -v tests`.
2. **pip install -r requirements.txt + run** - instaluje biblioteki z Twojego pliku i uruchamia `src/main.py`.
   Startuje tylko wtedy, gdy testy z kroku 1 przeszły na wszystkich wersjach Pythona.

Czerwone CI w trakcie pracy to normalny etap TDD, a nie błąd. Zadanie jest skończone,
gdy **oba kroki są zielone na wszystkich trzech wersjach Pythona**.
