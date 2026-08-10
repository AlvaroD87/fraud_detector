import { useQuery } from "@tanstack/react-query"
import { getFraudTransactions } from "../api/transactionApi";

export const useFraudTransactions = () => {
    return useQuery({
        queryKey: ["fraud-transactions"],
        queryFn: getFraudTransactions,
    });
}