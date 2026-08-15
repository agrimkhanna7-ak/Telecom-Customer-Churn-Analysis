import { Link } from 'react-router-dom'

function Navbar() {
  return (
    <nav className="navbar">

      <div className="navbar-logo">
        ChurnIQ
      </div>

      <div className="navbar-links">

        <Link to="/dashboard">
          Dashboard
        </Link>

        <Link to="/customers">
          Customers
        </Link>

        <Link to="/customer360">
          Customer 360
        </Link>

        <Link to="/copilot">
          Copilot
        </Link>

        

      </div>

    </nav>
  )
}

export default Navbar