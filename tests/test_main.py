"""
Testy jednostkowe dla API Expense Tracker.
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from main import app
from database import Base, get_db
from models import Expense

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    future=True
)

test_async_session_maker = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def override_get_db():
    """
    Generator dostarczający testową sesję bazy danych.
    
    Yields:
        AsyncSession: Testowa sesja bazy danych.
    """
    async with test_async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


# Nadpisanie zależności get_db
app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(scope="function")
async def setup_database():
    """
    Fixture tworzący i czyszczący bazę danych przed i po każdym teście.
    """
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(setup_database):
    """
    Fixture dostarczający klienta HTTP do testowania API.
    
    Args:
        setup_database: Fixture inicjalizująca bazę danych.
    
    Yields:
        AsyncClient: Klient HTTP do testowania.
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_get_expenses_empty(client: AsyncClient):
    """
    Test pobierania wydatków z pustej bazy danych.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    response = await client.get("/api/expenses")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_get_expenses_with_data(client: AsyncClient):
    """
    Test pobierania wydatków gdy istnieją dane.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expense_data = {
        "title": "Test Expense",
        "amount": 100.50,
        "category": "Jedzenie"
    }
    
    await client.post("/api/expenses", json=expense_data)
    response = await client.get("/api/expenses")
    assert response.status_code == 200
    
    expenses = response.json()
    assert len(expenses) == 1
    assert expenses[0]["title"] == "Test Expense"
    assert expenses[0]["amount"] == 100.50
    assert expenses[0]["category"] == "Jedzenie"


@pytest.mark.asyncio
async def test_create_expense_success(client: AsyncClient):
    """
    Test pomyślnego utworzenia wydatku.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expense_data = {
        "title": "Zakupy spożywcze",
        "amount": 250.75,
        "category": "Jedzenie"
    }
    
    response = await client.post("/api/expenses", json=expense_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["title"] == expense_data["title"]
    assert data["amount"] == expense_data["amount"]
    assert data["category"] == expense_data["category"]
    assert "id" in data
    assert "date" in data


@pytest.mark.asyncio
async def test_create_expense_invalid_amount(client: AsyncClient):
    """
    Test tworzenia wydatku z nieprawidłową kwotą (ujemną).
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expense_data = {
        "title": "Invalid Expense",
        "amount": -50.0,
        "category": "Test"
    }
    
    response = await client.post("/api/expenses", json=expense_data)
    assert response.status_code == 422  # Validation Error


@pytest.mark.asyncio
async def test_create_expense_missing_fields(client: AsyncClient):
    """
    Test tworzenia wydatku z brakującymi polami.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expense_data = {
        "title": "Incomplete"
    }
    
    response = await client.post("/api/expenses", json=expense_data)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_expense_by_id_success(client: AsyncClient):
    """
    Test pobierania pojedynczego wydatku po ID.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expense_data = {
        "title": "Test Expense",
        "amount": 150.0,
        "category": "Transport"
    }
    
    create_response = await client.post("/api/expenses", json=expense_data)
    expense_id = create_response.json()["id"]
    
    response = await client.get(f"/api/expenses/{expense_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == expense_id
    assert data["title"] == expense_data["title"]


@pytest.mark.asyncio
async def test_get_expense_by_id_not_found(client: AsyncClient):
    """
    Test pobierania nieistniejącego wydatku.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    response = await client.get("/api/expenses/9999")
    assert response.status_code == 404
    assert "nie istnieje" in response.json()["detail"]


@pytest.mark.asyncio
async def test_update_expense_success(client: AsyncClient):
    """
    Test pomyślnej aktualizacji wydatku.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expense_data = {
        "title": "Original Title",
        "amount": 100.0,
        "category": "Jedzenie"
    }
    
    create_response = await client.post("/api/expenses", json=expense_data)
    expense_id = create_response.json()["id"]
    
    update_data = {
        "title": "Updated Title",
        "amount": 200.0
    }
    
    response = await client.put(f"/api/expenses/{expense_id}", json=update_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["amount"] == 200.0
    assert data["category"] == "Jedzenie"


@pytest.mark.asyncio
async def test_update_expense_not_found(client: AsyncClient):
    """
    Test aktualizacji nieistniejącego wydatku.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    update_data = {"title": "New Title"}
    response = await client.put("/api/expenses/9999", json=update_data)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_expense_success(client: AsyncClient):
    """
    Test pomyślnego usunięcia wydatku.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expense_data = {
        "title": "To Delete",
        "amount": 50.0,
        "category": "Test"
    }
    
    create_response = await client.post("/api/expenses", json=expense_data)
    expense_id = create_response.json()["id"]
    
    response = await client.delete(f"/api/expenses/{expense_id}")
    assert response.status_code == 204
    
    get_response = await client.get(f"/api/expenses/{expense_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_expense_not_found(client: AsyncClient):
    """
    Test usuwania nieistniejącego wydatku.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    response = await client.delete("/api/expenses/9999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_full_crud_workflow(client: AsyncClient):
    """
    Test pełnego cyklu CRUD (Create, Read, Update, Delete).
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expense_data = {
        "title": "CRUD Test",
        "amount": 300.0,
        "category": "Edukacja"
    }
    
    create_response = await client.post("/api/expenses", json=expense_data)
    assert create_response.status_code == 201
    expense_id = create_response.json()["id"]
    
    read_response = await client.get(f"/api/expenses/{expense_id}")
    assert read_response.status_code == 200
    assert read_response.json()["title"] == "CRUD Test"
    
    update_response = await client.put(
        f"/api/expenses/{expense_id}",
        json={"amount": 350.0}
    )
    assert update_response.status_code == 200
    assert update_response.json()["amount"] == 350.0
    
    delete_response = await client.delete(f"/api/expenses/{expense_id}")
    assert delete_response.status_code == 204
    
    verify_response = await client.get(f"/api/expenses/{expense_id}")
    assert verify_response.status_code == 404


@pytest.mark.asyncio
async def test_multiple_expenses(client: AsyncClient):
    """
    Test tworzenia wielu wydatków i ich poprawnego pobierania.
    
    Args:
        client (AsyncClient): Klient HTTP.
    """
    expenses = [
        {"title": "Expense 1", "amount": 100.0, "category": "Jedzenie"},
        {"title": "Expense 2", "amount": 200.0, "category": "Transport"},
        {"title": "Expense 3", "amount": 300.0, "category": "Rozrywka"},
    ]
    
    for expense in expenses:
        response = await client.post("/api/expenses", json=expense)
        assert response.status_code == 201
    
    response = await client.get("/api/expenses")
    assert response.status_code == 200
    
    data = response.json()
    assert len(data) == 3
    
    titles = [e["title"] for e in data]
    assert "Expense 3" in titles
    assert "Expense 2" in titles
    assert "Expense 1" in titles
