import apiClient from "./api-client"

export const getFraudTransactions = async () => {
    const response = await apiClient.get("/transactions/get-fraud-transactions");
    return response.data
}