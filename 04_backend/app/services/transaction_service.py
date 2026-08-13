from app.dependencies import SessionDep
from app.models.transaction_model import TransactionDetailModel
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction_schema import TransactionEnrichedCreate


class TransactionService:
    def __init__(self, session: SessionDep) -> None:
        self.repository = TransactionRepository(session)
    
    async def create_transaction_enriched(self, transaction_enriched: TransactionEnrichedCreate) -> TransactionDetailModel:
        return await self.repository.create_transaction_enriched(transaction_enriched)

    async def get_fraud_transactions(self) -> list[TransactionDetailModel]:
        return await self.repository.get_fraud_transactions()

    async def get_fraud_stats(self) -> dict[str, int]:
        return await self.repository.get_fraud_stats()