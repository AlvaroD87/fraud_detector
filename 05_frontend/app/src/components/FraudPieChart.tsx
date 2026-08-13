import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { useFraudStats } from "../hooks/useFraudStats";

const FraudPieChart = () => {

    const {data, isLoading, error} = useFraudStats();

    // const data = { froud: 100, not_froud: 400 }

    if (isLoading) {
        return (
          <div className="flex flex-col justify-center items-center min-h-[300px] text-slate-500 gap-2">
            <div className="w-8 h-8 border-4 border-slate-200 border-t-indigo-600 rounded-full animate-spin" />
            <span>Loading flagged fraud transactions...</span>
          </div>
        )
    }
    
    if (error) {
        return (
            <div className="p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg flex items-center gap-3">
            <div>
                <h4 className="font-semibold">Failed to fetch fraud transactions</h4>
                <p className="text-sm">{error.message}</p>
            </div>
            </div>
        )
    }

    const COLORS = {
        Fraudulent: '#ef4444', // Red
        Legitimate: '#10b981', // Green
    }
    
    // Transform backend object into Recharts array format
    const chartData = [
        { name: 'Fraudulent', value: data.froud, color: COLORS.Fraudulent },
        { name: 'Legitimate', value: data.not_froud, color: COLORS.Legitimate },
    ]

    const total = data.froud + data.not_froud

    return (
        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-xs max-w-md w-full">
        <div className="mb-4 text-center">
            <h3 className="text-lg font-semibold text-slate-800">Transaction Breakdown</h3>
            <p className="text-xs text-slate-500">Total Analyzed: {total.toLocaleString()}</p>
        </div>

        <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
            <PieChart>
                <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                innerRadius={60} // Set > 0 for a Donut style chart
                outerRadius={85}
                paddingAngle={4}
                dataKey="value"
                label={({ name, percent }) =>
                    `${name} ${(percent * 100).toFixed(0)}%`
                }
                >
                {chartData.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                ))}
                </Pie>
                <Tooltip
                    formatter={(value: number) => [`${value} transactions`, 'Count']}
                    contentStyle={{
                        backgroundColor: '#ffffff',
                        borderRadius: '8px',
                        borderColor: '#e2e8f0',
                        fontSize: '12px',
                    }}
                />
                <Legend verticalAlign="bottom" height={36} />
            </PieChart>
            </ResponsiveContainer>
        </div>
        </div>
    )
}

export default FraudPieChart