import { BrowserRouter, Route, Routes } from "react-router"
import Dasboard from "./components/Dashboard"


function App() {
  
  return (
    <BrowserRouter>
      <div className="w-full p-4">
        <Routes>
          <Route path="/" element={<Dasboard/>}/>
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
