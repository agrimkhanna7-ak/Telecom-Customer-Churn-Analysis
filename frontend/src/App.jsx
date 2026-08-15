import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'

import Dashboard from './pages/Dashboard'
import Customers from './pages/Customers'
import Customer360 from './pages/Customer360'
import Copilot from './pages/Copilot'
import Navbar from './components/Navbar'
import './App.css'

function App() {
  return (
    <BrowserRouter> {/* BrowserRouter is a component that wraps the entire application and provides routing functionality */ }

      <Navbar />

      <Routes> {/*container for all the routes in the application*/}

        <Route
          path="/dashboard"
          element={<Dashboard />}
        /> {/*If the URL is /dashboard, display the Dashboard component. */}

        <Route
          path="/customers"
          element={<Customers />}
        /> {/*If the URL is /customers, display the Customers component. */}

        <Route
          path="/customer360/:customerId"
          element={<Customer360 />}
        />

        <Route
          path="/copilot/:customerId"
          element={<Copilot />}
        /> {/*If the URL is /copilot, display the Copilot component. */}

        

        <Route
          path="*"
          element={<Navigate to="/dashboard" />}
        /> {/*If the URL does not match any of the above routes, redirect to /dashboard. */}

      </Routes>

    </BrowserRouter>
  )
}

export default App