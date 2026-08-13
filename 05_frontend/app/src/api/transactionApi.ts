import apiClient from "./api-client"

export const getFraudTransactions = async () => {
    const response = await apiClient.get("/transactions/get-fraud-transactions");
    return response.data
}

export const getFraudStats = async () => {
    const response = await apiClient.get("/transactions/get-fraud-stats");
    return response.data
}

export const subscribeToFraudTransactionsStream = (
    onData: (data: any) => void,
    onError?: (error: Event) => void
) => {
    // API client base URL or direct URL to endpoint
    const eventSource = new EventSource("http://localhost:8000/transactions/fraud-transactions-stream")

    eventSource.onmessage = (event) => {
        try {
            const parsedData = JSON.parse(event.data)
            onData(parsedData)
        } catch (err) {
            console.error("Failed to parse SSE payload:", err)
        }
    }

    if (onError) {
        eventSource.onerror = onError
    }

    // Return disconnect cleanup function
    return () => {
        eventSource.close()
    }
}