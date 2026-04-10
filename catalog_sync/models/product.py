from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class Product(BaseModel):
    sku: str
    name: str
    price: float
    currency: str = "USD"
    quantity: int = 0
    updated_at: Optional[datetime] = None
    source: str = ""
    external_id: Optional[str] = None

class SyncResult(BaseModel):
    total_processed: int = 0
    created: int = 0
    updated: int = 0
    errors: int = 0
    error_details: List[str] = []
    duration_seconds: float = 0
