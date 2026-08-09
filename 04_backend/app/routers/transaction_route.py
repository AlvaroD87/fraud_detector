from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.schemas.transaction_schema import (
    TransactionEnrichedCreate,
    TransactionEnrichedResponse,
)
from app.services.transaction_service import TransactionService

router = APIRouter(prefix="/transactions", tags=["Transactions"])

ServiceDep = Annotated[TransactionService, Depends()]

@router.post("/create", response_model=TransactionEnrichedResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction_enriched(transaction_enriched: TransactionEnrichedCreate, service: ServiceDep):
    return await service.create_transaction_enriched(transaction_enriched)