import { useQuery } from "@tanstack/react-query"
import { getFraudStats } from "../api/transactionApi";

export const useFraudStats = () => {

    // 1. Initial query fetch (or fallback)
    return useQuery({
        queryKey: ["fraud-stats"],
        queryFn: getFraudStats,
        // Refetch data every 10 seconds (value is in milliseconds)
        refetchInterval: 10000, 
        // Optional: Keep polling even if the user switches browser tabs
        refetchIntervalInBackground: true,
    });

}