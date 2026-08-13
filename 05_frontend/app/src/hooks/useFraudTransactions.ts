import { useQuery } from "@tanstack/react-query"
import { getFraudTransactions } from "../api/transactionApi";

export const useFraudTransactions = () => {

    // 1. Initial query fetch (or fallback)
    return useQuery({
        queryKey: ["fraud-transactions"],
        queryFn: getFraudTransactions,
        // Refetch data every 3 seconds (value is in milliseconds)
        refetchInterval: 3000, 
        // Optional: Keep polling even if the user switches browser tabs
        refetchIntervalInBackground: true,
    });

}