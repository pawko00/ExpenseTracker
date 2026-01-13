# Expense Tracker

Aplikacja do śledzenia wydatków z REST API, WebSocket i prostym frontendem. Backend na FastAPI, baza SQLite.

## Czym to jest

Projekt zaliczeniowy, który pokazuje:
- REST API z pełnym CRUD
- Asynchroniczny WebSocket z informacjami o serwerze
- Integrację FastAPI z bazą danych
- Testy jednostkowe
- Type annotations i dokumentację kodu

Funkcjonalnie - prosty tracker wydatków gdzie możesz dodawać, edytować i usuwać wpisy przez API lub frontend.

## Stack technologiczny

- Python 3.11+
- FastAPI (backend framework)
- SQLAlchemy z async support
- SQLite (baza danych)
- Pydantic (walidacja)
- pytest + httpx (testy)
- Docker (opcjonalnie)

## Struktura Projektu

```
projekt_python/
├── main.py              # Główna aplikacja FastAPI
├── database.py          # Konfiguracja bazy danych
├── models.py            # Modele SQLAlchemy
├── schemas.py           # Schematy Pydantic
├── requirements.txt     # Zależności
├── Dockerfile           # Konteneryzacja
├── docker-compose.yml   # Orkiestracja Docker
├── .dockerignore        # Ignorowane pliki Docker
├── static/
│   └── index.html      # Frontend aplikacji
└── tests/
    ├── __init__.py
    └── test_main.py    # Testy jednostkowe
```

## Instalacja i Uruchomienie

### Metoda 1: Środowisko Wirtualne (venv)

#### Krok 1: Utworzenie środowiska wirtualnego
```bash
python -m venv venv
```

## Jak uruchomić

### Opcja 1: Środowisko wirtualne

```bash
# Stwórz i aktywuj venv
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/macOS

# Zainstaluj zależności
pip install -r requirements.txt

# Uruchom serwer
python main.py
```

AplEndpointy API

Podstawowe operacje na wydatkach:

```
GET    /api/expenses       - pobierz wszystkie wydatki
GET    /api/expenses/{id}  - pobierz konkretny wydatek
POST   /api/expenses       - dodaj nowy wydatek
PUT    /api/expenses/{id}  - zaktualizuj wydatek
DELETE /api/expenses/{id}  - usuń wydatek
```

WebSocket endpoint: `ws://localhost:8000/ws/status`

Zwraca w JSON:
- status serwera
- aktualny czas
- uptime

### Przykładowe zapytanie

```bash
curl -X POST http://localhost:8000/api/expenses \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Zakupy spożywcze",
    "amount": 150.50,
Projekt ma ~15 testów jednostkowych pokrywających wszystkie operacje CRUD i scenariusze błędów.

```bash
# Uruchom wszystkie testy
pytest

# Z większą ilością info
pytest -v

# Z coverage
pytest --cov
```

Testy używają in-memory SQLite, więc nie ruszają prawdziwej bazy.

## Struktura projektu

```
projekt_python/
├── main.py              # główna aplikacja FastAPI
├── database.py          # setup bazy danych
├── models.py            # modele SQLAlchemy
├── schemas.py           # schematy Pydantic do walidacji
├── requirements.txt     # zależności Pythona
├── Dockerfile           # kontener Docker
├── docker-compose.yml   # orchestracja
├── static/
│   └── index.html      # frontend
└── tests/
    └── test_main.py    # testy pytest
```

## Dodatkowe info

- Cały kod ma type hints
- Każda funkcja/klasa ma docstring
- Asynchroniczne operacje bazodanowe (aiosqlite)
- Walidacja danych przez Pydantic
- Obsługa błędów (404, 422, etc.)

Baza danych (expenses.db) tworzy się automatycznie przy pierwszym uruchomieniuz wszystko przetestować klikając.T   /api/expenses       - dodaj wydatek
PUT    /api/expenses/{id}  - edytuj wydatek
DELETE /api/expenses/{id}  - usuń wydatek
```

WebSocket: `ws://localhost:8000/ws/status`

Dokumentacja: http://localhost:8000/docs

## Przykład użycia

```json
POST /api/expenses
{
  "title": "Zakupy",
  "amount": 150.50,
  "category": "Jedzenie"
}
```

## Testy

```bash
pytest
```

15 testów pokrywających CRUD + scenariusze błędów.

