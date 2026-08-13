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

@router.get("/get-fraud-transactions", response_model=list[TransactionEnrichedResponse], status_code=status.HTTP_200_OK)
async def get_fraud_transactions(service:ServiceDep):
    return await service.get_fraud_transactions()

@router.get("/get-fraud-stats", response_model=dict[str, int], status_code=status.HTTP_200_OK)
async def get_fraud_stats(service:ServiceDep):
    return await service.get_fraud_stats()