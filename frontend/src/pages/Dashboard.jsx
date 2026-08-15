import { Link } from 'react-router-dom'
import { useEffect, useState } from 'react'

import KPICard from '../components/kpi'
import ChurnByContract from '../components/ChurnByContract'
import RiskDistribution from '../components/RiskDistribution'
import ChurnByTenure from '../components/ChurnByTenure'

function Dashboard() {

    const [dashboardData, setDashboardData] = useState(null)

    useEffect(() => {

        fetch('http://127.0.0.1:8000/api/dashboard')

            .then((response) => response.json())

            .then((data) => {
                setDashboardData(data)
            })

    }, [])


    if (!dashboardData) {
        return <h2>Loading Dashboard...</h2>
    }

    return (
        <div className="dashboard">

            {/* Page Header */}

            <div className="dashboard-header">

                <h1>
                    Telecom Customer Retention Platform
                </h1>

                <p>
                    AI-powered customer churn intelligence and retention system.
                </p>

            </div>


            {/* Customer Risk KPIs */}

            <div className="kpi-container">

                <KPICard
                    title="Total Customers"
                    value={dashboardData.total_customers}
                />

                <KPICard
                    title="High Risk"
                    value={dashboardData.high_risk}
                />

                <KPICard
                    title="Medium Risk"
                    value={dashboardData.medium_risk}
                />

                <KPICard
                    title="Low Risk"
                    value={dashboardData.low_risk}
                />

            </div>


            {/* Business KPIs */}

            <div className="business-kpi-container">

                <KPICard
                    title="Churn Rate"
                    value={`${dashboardData.churn_rate}%`}
                />

                <KPICard
                    title="Revenue at Risk"
                    value={`$${dashboardData.revenue_at_risk.toLocaleString()}`}
                />

            </div>


            {/* Main Analytics */}

            <div className="contract-chart">

                <ChurnByContract />

            </div>


            {/* Lower Analytics */}

            <div className="analytics-grid">

                <div>
                    <RiskDistribution />
                </div>

                <div>
                    <ChurnByTenure />
                </div>

            </div>


            {/* Customers Button */}

            <div className="dashboard-action">

                <Link to="/customers">
                    <button>
                        View Customers
                    </button>
                </Link>

            </div>

        </div>
    )
}

export default Dashboard