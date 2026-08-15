import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer
} from 'recharts'

import { useEffect, useState } from 'react'


function ChurnByContract() {

    // State to store data coming from FastAPI
    const [data, setData] = useState([])


    // Fetch churn by contract data from backend
    useEffect(() => {

        fetch('http://127.0.0.1:8000/api/churn-by-contract')

            .then(response => response.json())

            .then(result => {
                setData(result)
            })

    }, [])


    return (
        <div className="chart-card">

            <h3>Churn by Contract</h3>

            <ResponsiveContainer width="100%" height={300}>

                <BarChart data={data}>

                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis dataKey="contract" />

                    <YAxis />

                    <Tooltip />

                    <Bar
                        dataKey="churn_rate"
                        fill="#4f46e5"
                    />

                </BarChart>

            </ResponsiveContainer>

        </div>
    )
}


export default ChurnByContract