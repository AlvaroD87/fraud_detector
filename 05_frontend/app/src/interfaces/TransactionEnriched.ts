interface Transaction{
    "transaction": {
      "amount": number,
      "user_id": string,
      "currency": string,
      "location": string,
      "timestamp": number,
      "transaction_id": string
    },
    "id": string
}

export default interface TransactionEnriched{
    "user_id": string,
    "froud_score": number,
    "froud_reasons": string[],
    "id": string,
    "transactions": Transaction[]
}