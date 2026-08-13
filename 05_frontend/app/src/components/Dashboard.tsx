import FraudPieChart from "./FraudPieChart"
import FraudTransactionList from "./FraudTransactionList"

const Dasboard = () => {
    return (
        <div className="flex h-screen w-screen overflow-hidden bg-slate-50">
            {/* Left half: Full height, 50% width, scrollable vertically */}
            <div className="w-1/2 h-full overflow-y-auto border-r border-slate-200 p-4">
                <FraudTransactionList />
            </div>

            {/* Right half placeholder */}
            <div className="w-1/2 h-1/2 flex items-center justify-center p-4 text-slate-400">
                {/* <span>Select a transaction to view details</span> */}
                <FraudPieChart/>
            </div>
        </div>
    )
}

export default Dasboard