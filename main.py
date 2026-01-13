"""
Aplikacja FastAPI: Expense Tracker z pełnym CRUD API i WebSocket.
"""
import asyncio
from datetime import datetime
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from database import get_db, init_db
from models import Expense
from schemas import ExpenseCreate, ExpenseUpdate, ExpenseResponse, ServerStatus


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Zarządzanie cyklem życia aplikacji.
    Inicjalizuje bazę danych przy starcie aplikacji.
    
    Args:
        app (FastAPI): Instancja aplikacji FastAPI.
    """
    await init_db()
    print("Database initialized")
    print("Expense Tracker API started")
    print("Docs: http://localhost:8000/docs")
    print("Frontend: http://localhost:8000")
    print("WebSocket: ws://localhost:8000/ws/status")
    yield
    print("Shutting down")


app = FastAPI(
    title="Expense Tracker API",
    description="API do zarządzania wydatkami z WebSocket do monitorowania statusu serwera",
    version="1.0.0",
    lifespan=lifespan
)

app.mount("/static", StaticFiles(directory="static"), name="static")

server_start_time = datetime.now()


@app.get("/", response_class=HTMLResponse)
async def root():
    """
    Strona główna - przekierowanie do interfejsu użytkownika.
    
    Returns:
        HTMLResponse: Przekierowanie do pliku index.html.
    """
    with open("static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.get("/api/expenses", response_model=List[ExpenseResponse])
async def get_expenses(db: AsyncSession = Depends(get_db)) -> List[ExpenseResponse]:
    """
    Pobiera wszystkie wydatki z bazy danych.
    
    Args:
        db (AsyncSession): Sesja bazy danych.
    
    Returns:
        List[ExpenseResponse]: Lista wszystkich wydatków.
    """
    result = await db.execute(select(Expense).order_by(Expense.date.desc()))
    expenses = result.scalars().all()
    return expenses


@app.get("/api/expenses/{expense_id}", response_model=ExpenseResponse)
async def get_expense(expense_id: int, db: AsyncSession = Depends(get_db)) -> ExpenseResponse:
    """
    Pobiera pojedynczy wydatek po ID.
    
    Args:
        expense_id (int): ID wydatku do pobrania.
        db (AsyncSession): Sesja bazy danych.
    
    Returns:
        ExpenseResponse: Dane wydatku.
    
    Raises:
        HTTPException: Gdy wydatek nie zostanie znaleziony (404).
    """
    result = await db.execute(select(Expense).where(Expense.id == expense_id))
    expense = result.scalar_one_or_none()
    
    if expense is None:
        raise HTTPException(status_code=404, detail=f"Wydatek o ID {expense_id} nie istnieje")
    
    return expense


@app.post("/api/expenses", response_model=ExpenseResponse, status_code=201)
async def create_expense(
    expense_data: ExpenseCreate,
    db: AsyncSession = Depends(get_db)
) -> ExpenseResponse:
    """
    Tworzy nowy wydatek.
    
    Args:
        expense_data (ExpenseCreate): Dane nowego wydatku.
        db (AsyncSession): Sesja bazy danych.
    
    Returns:
        ExpenseResponse: Utworzony wydatek.
    """
    new_expense = Expense(
        title=expense_data.title,
        amount=expense_data.amount,
        category=expense_data.category
    )
    
    db.add(new_expense)
    await db.commit()
    await db.refresh(new_expense)
    
    return new_expense


@app.put("/api/expenses/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: int,
    expense_data: ExpenseUpdate,
    db: AsyncSession = Depends(get_db)
) -> ExpenseResponse:
    """
    Aktualizuje istniejący wydatek.
    
    Args:
        expense_id (int): ID wydatku do aktualizacji.
        expense_data (ExpenseUpdate): Nowe dane wydatku.
        db (AsyncSession): Sesja bazy danych.
    
    Returns:
        ExpenseResponse: Zaktualizowany wydatek.
    
    Raises:
        HTTPException: Gdy wydatek nie zostanie znaleziony (404).
    """
    result = await db.execute(select(Expense).where(Expense.id == expense_id))
    expense = result.scalar_one_or_none()
    
    if expense is None:
        raise HTTPException(status_code=404, detail=f"Wydatek o ID {expense_id} nie istnieje")
    
    update_data = expense_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(expense, field, value)
    
    await db.commit()
    await db.refresh(expense)
    
    return expense


@app.delete("/api/expenses/{expense_id}", status_code=204)
async def delete_expense(expense_id: int, db: AsyncSession = Depends(get_db)) -> None:
    """
    Usuwa wydatek po ID.
    
    Args:
        expense_id (int): ID wydatku do usunięcia.
        db (AsyncSession): Sesja bazy danych.
    
    Raises:
        HTTPException: Gdy wydatek nie zostanie znaleziony (404).
    """
    result = await db.execute(select(Expense).where(Expense.id == expense_id))
    expense = result.scalar_one_or_none()
    
    if expense is None:
        raise HTTPException(status_code=404, detail=f"Wydatek o ID {expense_id} nie istnieje")
    
    await db.execute(delete(Expense).where(Expense.id == expense_id))
    await db.commit()


@app.websocket("/ws/status")
async def websocket_status(websocket: WebSocket) -> None:
    """
    Endpoint WebSocket przesyłający status serwera co 10 sekund.
    
    Args:
        websocket (WebSocket): Połączenie WebSocket z klientem.
    """
    await websocket.accept()
    print("WebSocket connected")
    
    try:
        while True:
            current_time = datetime.now()
            uptime = current_time - server_start_time
            
            status_data = ServerStatus(
                status="online",
                current_time=current_time.strftime("%Y-%m-%d %H:%M:%S"),
                message=f"Serwer aktywny od {uptime.seconds // 3600}h {(uptime.seconds % 3600) // 60}m"
            )
            
            await websocket.send_json(status_data.model_dump())
            await asyncio.sleep(10)
            
    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
