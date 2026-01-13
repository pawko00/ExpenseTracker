"""
Modele danych dla aplikacji Expense Tracker.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base


class Expense(Base):
    """
    Model reprezentujący wydatek w systemie.
    
    Attributes:
        id (int): Unikalny identyfikator wydatku (klucz główny).
        title (str): Tytuł/nazwa wydatku.
        amount (float): Kwota wydatku.
        category (str): Kategoria wydatku.
        date (datetime): Data i czas utworzenia wydatku.
    """
    __tablename__ = "expenses"
    
    id: int = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title: str = Column(String(255), nullable=False)
    amount: float = Column(Float, nullable=False)
    category: str = Column(String(100), nullable=False)
    date: datetime = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self) -> str:
        """
        Zwraca reprezentację tekstową obiektu Expense.
        
        Returns:
            str: Czytelna reprezentacja wydatku.
        """
        return f"<Expense(id={self.id}, title='{self.title}', amount={self.amount}, category='{self.category}')>"
