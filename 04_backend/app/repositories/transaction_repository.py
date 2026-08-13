from sqlalchemy import func, text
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

        # 1. Extract the 'timestamp' key from the JSON column as an integer
        timestamp_int = TransactionModel.transaction['timestamp'].as_integer()

        # 2. Convert Unix timestamp (seconds) into a PostgreSQL Timestamp
        timestamp_datetime = func.to_timestamp(timestamp_int)

        # 3. Calculate cut-off time (Current Time - 24 Hours)
        cutoff_time = func.now() - text("INTERVAL '5 min'")

        query = (
            select(TransactionDetailModel)
            .options(selectinload(TransactionDetailModel.transactions))
            .join(TransactionModel)
            .where(
                timestamp_datetime >= cutoff_time,
                TransactionDetailModel.froud_score > 0,
                func.cardinality(TransactionDetailModel.froud_reasons) > 1
            )
            .order_by(timestamp_datetime.desc())
        )

        result = await self.session.execute(query)
        return result.unique().scalars().all()

    async def get_fraud_stats(self) -> dict[str, int]:
        # 1. Extract the 'timestamp' key from the JSON column as an integer
        timestamp_int = TransactionModel.transaction['timestamp'].as_integer()

        # 2. Convert Unix timestamp (seconds) into a PostgreSQL Timestamp
        timestamp_datetime = func.to_timestamp(timestamp_int)

        # 3. Calculate cut-off time (Current Time - 24 Hours)
        cutoff_time = func.now() - text("INTERVAL '5 min'")

        # Build query using conditional COUNT filters
        stmt = select(
            func.count()
            .filter(TransactionDetailModel.froud_score > 0)
            .label("total_froud_transactions"),
            func.count()
            .filter(TransactionDetailModel.froud_score == 0)
            .label("total_not_froud_transactions"),
        ).where(
            timestamp_datetime >= cutoff_time,
        )

        result = await self.session.execute(stmt)
        row = result.one()

        return {
            "froud": row.total_froud_transactions,
            "not_froud": row.total_not_froud_transactions,
        }
