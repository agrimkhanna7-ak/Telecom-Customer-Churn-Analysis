import {
    PieChart,
    Pie,
    Cell,
    Tooltip,
    ResponsiveContainer,
    Legend
} from 'recharts'

import { useEffect, useState } from 'react'


function RiskDistribution() {

    // State to store risk data coming from FastAPI
    const [data, setData] = useState([])


    // Fetch risk distribution from backend
    useEffect(() => {

        fetch('http://127.0.0.1:8000/api/risk-distribution')

            .then(response => response.json())

            .then(result => {
                setData(result)
            })

    }, [])


    // Colors for the three risk levels
    const COLORS = [
        '#22c55e',
        '#f59e0b',
        '#ef4444'
    ]


    return (
        <div className="chart-card">

            <h3>Risk Distribution</h3>

            <ResponsiveContainer width="100%" height={300}>

                <PieChart>

                    <Pie
                        data={data}
                        dataKey="count"
                        nameKey="risk"
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={100}
                        label
                    >

                        {data.map((entry, index) => (
                            <Cell
                                key={`cell-${index}`}
                                fill={COLORS[index % COLORS.length]}
                            />
                        ))}

                    </Pie>

                    <Tooltip />

                    <Legend />

                </PieChart>

            </ResponsiveContainer>

        </div>
    )
}


export default RiskDistribution