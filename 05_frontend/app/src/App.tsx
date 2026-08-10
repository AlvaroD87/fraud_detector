import { BrowserRouter, Route, Routes } from "react-router"
import FraudTransactionList from "./components/FraudTransactionList"


function App() {
  
  return (
    <BrowserRouter>
      <div className="w-full p-4">
        <Routes>
          <Route path="/" element={<FraudTransactionList/>}/>
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
