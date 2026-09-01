import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

function Customers() {

    // Store all customers received from FastAPI
    const [customers, setCustomers] = useState([])

    // Search state
    const [search, setSearch] = useState('')

    // Filter states
    const [riskFilter, setRiskFilter] = useState('All Risks')
    const [contractFilter, setContractFilter] = useState('All Contracts')
    const [churnFilter, setChurnFilter] = useState('All Churn')

    // Loading state
    const [loading, setLoading] = useState(true)

    // Error state
    const [error, setError] = useState('')


    // Get customer data from FastAPI
    useEffect(() => {

        fetch('http://127.0.0.1:8000/api/customers')

            .then((response) => {

                if (!response.ok) {
                    throw new Error('Failed to fetch customers')
                }

                return response.json()
            })

            .then((data) => {

                // Store the data received from FastAPI
                setCustomers(data)

                // Loading is finished
                setLoading(false)
            })

            .catch((error) => {

                console.error(error)

                setError('Unable to load customer data.')

                setLoading(false)
            })

    }, [])


    // Filter customers
    const filteredCustomers = customers.filter((customer) => {

        const matchesSearch =
            customer.customerid
                .toLowerCase()
                .includes(search.toLowerCase())


        const matchesRisk =
            riskFilter === 'All Risks' ||
            customer.Risk_Tier === riskFilter


        const matchesContract =
            contractFilter === 'All Contracts' ||
            customer.contract === contractFilter


        const matchesChurn =
            churnFilter === 'All Churn' ||
            customer.churn_label === churnFilter


        return (
            matchesSearch &&
            matchesRisk &&
            matchesContract &&
            matchesChurn
        )
    })


    return (

        <div className="customers-page">

            {/* Page Header */}

            <div className="customers-header">

                <h1>
                    Customer Directory
                </h1>

                <p>
                    Browse and analyze telecom customers.
                </p>

            </div>


            {/* Controls */}

            <div className="customer-controls">

                {/* Search */}

                <input
                    type="text"
                    placeholder="Search Customer ID..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />


                {/* Risk Filter */}

                <select
                    value={riskFilter}
                    onChange={(e) => setRiskFilter(e.target.value)}
                >

                    <option>All Risks</option>
                    <option>High Risk</option>
                    <option>Medium Risk</option>
                    <option>Low Risk</option>

                </select>


                {/* Contract Filter */}

                <select
                    value={contractFilter}
                    onChange={(e) => setContractFilter(e.target.value)}
                >

                    <option>All Contracts</option>
                    <option>Month-to-month</option>
                    <option>One year</option>
                    <option>Two year</option>

                </select>


                {/* Churn Filter */}

                <select
                    value={churnFilter}
                    onChange={(e) => setChurnFilter(e.target.value)}
                >

                    <option>All Churn</option>
                    <option>Yes</option>
                    <option>No</option>

                </select>

            </div>


            {/* Loading message */}

            {loading && (
                <p>Loading customers...</p>
            )}


            {/* Error message */}

            {error && (
                <p>{error}</p>
            )}


            {/* Customer Table */}

            {!loading && !error && (

                <div className="customer-table-container">

                    <table>

                        <thead>

                            <tr>

                                <th>Customer ID</th>

                                <th>Tenure</th>

                                <th>Contract</th>

                                <th>Monthly Charges</th>

                                <th>Churn</th>

                                <th>Risk</th>

                            </tr>

                        </thead>


                        <tbody>

                            {filteredCustomers.map((customer) => (/*to create one table row for every filtered customer*/ 

                                <tr key={customer.customerid}>

                                    <td>
                                        <Link to={`/customer360/${customer.customerid}`}>
                                            {customer.customerid}
                                        </Link>
                                    </td>

                                    <td>
                                        {customer.tenure_months} months
                                    </td>

                                    <td>
                                        {customer.contract}
                                    </td>

                                    <td>
                                        ${customer.monthly_charges}
                                    </td>

                                    <td>
                                        {customer.churn_label}
                                    </td>

                                    <td>
                                        {customer.Risk_Tier}
                                    </td>

                                </tr>

                            ))}

                        </tbody>

                    </table>

                </div>

            )}

        </div>
    )
}

export default Customers