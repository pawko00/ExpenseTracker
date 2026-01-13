"""
Schematy Pydantic do walidacji danych API.
"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class ExpenseBase(BaseModel):
    """
    Bazowy schemat dla wydatku.
    
    Attributes:
        title (str): Tytuł wydatku.
        amount (float): Kwota wydatku (musi być dodatnia).
        category (str): Kategoria wydatku.
    """
    title: str = Field(..., min_length=1, max_length=255, description="Tytuł wydatku")
    amount: float = Field(..., gt=0, description="Kwota wydatku (musi być większa od 0)")
    category: str = Field(..., min_length=1, max_length=100, description="Kategoria wydatku")


class ExpenseCreate(ExpenseBase):
    """
    Schemat do tworzenia nowego wydatku.
    Dziedziczy wszystkie pola z ExpenseBase.
    """
    pass


class ExpenseUpdate(BaseModel):
    """
    Schemat do aktualizacji istniejącego wydatku.
    Wszystkie pola są opcjonalne.
    
    Attributes:
        title (Optional[str]): Nowy tytuł wydatku.
        amount (Optional[float]): Nowa kwota wydatku.
        category (Optional[str]): Nowa kategoria wydatku.
    """
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    amount: Optional[float] = Field(None, gt=0)
    category: Optional[str] = Field(None, min_length=1, max_length=100)


class ExpenseResponse(ExpenseBase):
    """
    Schemat odpowiedzi API zawierający pełne dane wydatku.
    
    Attributes:
        id (int): Unikalny identyfikator wydatku.
        date (datetime): Data i czas utworzenia wydatku.
    """
    id: int = Field(..., description="Unikalny identyfikator wydatku")
    date: datetime = Field(..., description="Data i czas utworzenia wydatku")
    
    model_config = ConfigDict(from_attributes=True)


class ServerStatus(BaseModel):
    """
    Schemat statusu serwera wysyłanego przez WebSocket.
    
    Attributes:
        status (str): Status serwera (np. "online").
        current_time (str): Aktualny czas serwera.
        message (str): Dodatkowa wiadomość.
    """
    status: str = Field(..., description="Status serwera")
    current_time: str = Field(..., description="Aktualny czas serwera")
    message: str = Field(..., description="Komunikat statusu")
