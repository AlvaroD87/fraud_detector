from sqlalchemy import func
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.dependencies import SessionDep
from app.models.transaction_model import TransactionDetailModel, TransactionModel
from app.schemas.transaction_schema import TransactionEnrichedCreate


class TransactionRepository:
    def __init__(self, session: SessionDep):
        self.session = session
    
    async def create_transaction_enriched(self, transaction_enriched: TransactionEnrichedCreate) -> TransactionDetailModel:
        
        transaction_froud_detail = transaction_enriched.model_dump(exclude={"transactions"})
        db_transaction_detail = TransactionDetailModel(**transaction_froud_detail)

        if transaction_enriched.transactions:
            db_transaction_detail.transactions = [
                TransactionModel(transaction=transaction)
                for transaction in transaction_enriched.transactions
            ]
        
        self.session.add(db_transaction_detail)
        await self.session.commit()
        await self.session.refresh(db_transaction_detail, attribute_names=["transactions"])
        return db_transaction_detail

    async def get_fraud_transactions(self) -> list[TransactionDetailModel]:
        
        query = (
            select(TransactionDetailModel)
            .options(selectinload(TransactionDetailModel.transactions))
            .where(
                TransactionDetailModel.froud_score > 0,
                func.cardinality(TransactionDetailModel.froud_reasons) > 1
            )
            .limit(20)
        )

        result = await self.session.execute(query)

        return result.unique().scalars().all()