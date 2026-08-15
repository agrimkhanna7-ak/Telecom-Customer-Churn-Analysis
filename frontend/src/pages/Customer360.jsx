import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'


function Customer360() {

    // Get customer ID from URL
    const { customerId } = useParams()

    // Used to navigate to Copilot page
    const navigate = useNavigate()


    // =====================================================
    // STATE
    // =====================================================

    // Customer information
    const [customer, setCustomer] = useState(null)

    // Customer loading status
    const [loading, setLoading] = useState(true)

    // Customer error
    const [error, setError] = useState('')


    // SHAP explanation
    const [shapData, setShapData] = useState(null)

    // SHAP loading status
    const [shapLoading, setShapLoading] = useState(true)

    // SHAP error
    const [shapError, setShapError] = useState('')


    // =====================================================
    // FETCH CUSTOMER INFORMATION
    // =====================================================

    useEffect(() => {

        setLoading(true)
        setError('')

        fetch(
            `http://127.0.0.1:8000/api/customers/${customerId}`
        )

            .then((response) => {

                if (!response.ok) {
                    throw new Error('Customer not found')
                }

                return response.json()
            })

            .then((data) => {

                setCustomer(data)
                setLoading(false)

            })

            .catch((error) => {

                setError(error.message)
                setLoading(false)

            })

    }, [customerId])


    // =====================================================
    // FETCH SHAP EXPLANATION
    // =====================================================

    useEffect(() => {

        setShapLoading(true)
        setShapError('')
        setShapData(null)

        fetch(
            `http://127.0.0.1:8000/api/customers/${customerId}/shap`
        )

            .then((response) => {

                if (!response.ok) {
                    throw new Error(
                        'Unable to load SHAP explanation'
                    )
                }

                return response.json()
            })

            .then((data) => {

                setShapData(data)
                setShapLoading(false)

            })

            .catch((error) => {

                setShapError(error.message)
                setShapLoading(false)

            })

    }, [customerId])


    // =====================================================
    // FORMAT SHAP FEATURE NAMES
    // =====================================================

    const formatFeatureName = (feature) => {

        const featureMap = {

            tenure_months: 'Tenure',

            monthly_charges: 'Monthly Charges',

            total_charges: 'Total Charges',

            'internet_service_Fiber optic':
                'Fiber Optic Internet',

            internet_service_No:
                'No Internet Service',

            dependents_Yes:
                'Dependents',

            partner_Yes:
                'Partner',

            senior_citizen_Yes:
                'Senior Citizen',

            online_security_Yes:
                'Online Security',

            online_security_No_internet_service:
                'No Internet Security Service',

            streaming_movies_Yes:
                'Streaming Movies',

            streaming_movies_No_internet_service:
                'No Internet Service for Streaming Movies',

            streaming_tv_Yes:
                'Streaming TV',

            streaming_tv_No_internet_service:
                'No Internet Service for Streaming TV',

            multiple_lines_Yes:
                'Multiple Lines',

            multiple_lines_No_phone_service:
                'No Phone Service',

            contract_Two_year:
                'Two-Year Contract',

            contract_One_year:
                'One-Year Contract',

            payment_method_Electronic_check:
                'Electronic Check',

            paperless_billing_Yes:
                'Paperless Billing',

            phone_service_Yes:
                'Phone Service',

            device_protection_Yes:
                'Device Protection',

            tech_support_Yes:
                'Tech Support'

        }

        return featureMap[feature] || feature
    }


    // =====================================================
    // LOADING STATE
    // =====================================================

    if (loading) {

        return (

            <div className="customer360-page">

                <h1>
                    Loading Customer...
                </h1>

            </div>

        )
    }


    // =====================================================
    // ERROR STATE
    // =====================================================

    if (error) {

        return (

            <div className="customer360-page">

                <h1>
                    Customer Not Found
                </h1>

                <p>
                    {error}
                </p>

            </div>

        )
    }


    // =====================================================
    // CUSTOMER 360 PAGE
    // =====================================================

    return (

        <div className="customer360-page">


            {/* =================================================
                PAGE HEADER
            ================================================= */}

            <div className="customer360-header">

                <h1>
                    Customer 360
                </h1>

                <p>
                    Complete customer profile and churn intelligence
                </p>

            </div>


            {/* =================================================
                CUSTOMER OVERVIEW
            ================================================= */}

            <div className="customer360-card">

                <h2>
                    Customer Overview
                </h2>


                <div className="customer360-grid">


                    <div>

                        <span>
                            Customer ID
                        </span>

                        <strong>
                            {customer.customerid}
                        </strong>

                    </div>


                    <div>

                        <span>
                            Tenure
                        </span>

                        <strong>
                            {customer.tenure_months} months
                        </strong>

                    </div>


                    <div>

                        <span>
                            Contract
                        </span>

                        <strong>
                            {customer.contract}
                        </strong>

                    </div>


                    <div>

                        <span>
                            Monthly Charges
                        </span>

                        <strong>
                            ${customer.monthly_charges}
                        </strong>

                    </div>


                </div>

            </div>


            {/* =================================================
                CHURN INFORMATION
            ================================================= */}

            <div className="customer360-two-column">


                <div className="customer360-card">

                    <h2>
                        Churn Status
                    </h2>

                    <div className="customer360-big-value">

                        {customer.churn_label}

                    </div>

                </div>


                <div className="customer360-card">

                    <h2>
                        Risk Level
                    </h2>

                    <div className="customer360-big-value">

                        {customer.Risk_Tier}

                    </div>

                </div>


            </div>


            {/* =================================================
                CHURN INTELLIGENCE
            ================================================= */}

            <div className="customer360-card">

                <h2>
                    Churn Intelligence
                </h2>


                <div className="customer360-grid">


                    <div>

                        <span>
                            Churn Probability
                        </span>

                        <strong>

                            {(customer.Churn_Probability * 100).toFixed(2)}%

                        </strong>

                    </div>


                    <div>

                        <span>
                            Churn Score
                        </span>

                        <strong>
                            {customer.churn_score}
                        </strong>

                    </div>


                    <div>

                        <span>
                            Customer Segment
                        </span>

                        <strong>
                            {customer.Customer_Segment}
                        </strong>

                    </div>


                    <div>

                        <span>
                            Churn Reason
                        </span>

                        <strong>
                            {customer.churn_reason}
                        </strong>

                    </div>


                </div>

            </div>


            {/* =================================================
                ML EXPLAINABILITY
            ================================================= */}

            <div className="customer360-card ml-explainability">

                <h2>
                    ML Explainability
                </h2>


                {/* SHAP LOADING */}

                {shapLoading && (

                    <p>
                        Loading churn explanation...
                    </p>

                )}


                {/* SHAP ERROR */}

                {shapError && (

                    <p>
                        {shapError}
                    </p>

                )}


                {/* SHAP DATA */}

                {shapData && (

                    <>

                        {/* =====================================
                            ML SUMMARY
                        ===================================== */}

                        <div className="ml-summary">


                            {/* ML CHURN PROBABILITY */}

                            <div className="ml-summary-card">

                                <span>
                                    ML Churn Probability
                                </span>

                                <strong>

                                    {
                                        (
                                            shapData.model_churn_probability * 100
                                        ).toFixed(2)
                                    }%

                                </strong>

                            </div>


                            {/* ML PREDICTION */}

                            <div className="ml-summary-card">

                                <span>
                                    ML Prediction
                                </span>

                                <strong>

                                    {
                                        shapData.model_prediction === 1
                                            ? 'Likely to Churn'
                                            : 'Likely to Stay'
                                    }

                                </strong>

                            </div>


                        </div>


                        {/* =====================================
                            TOP CHURN DRIVERS
                        ===================================== */}

                        <div className="shap-section">

                            <h3>
                                Top Churn Drivers
                            </h3>


                            <div className="shap-list">

                                {shapData.top_features.map(
                                    (item, index) => {

                                        const increasesChurn =
                                            item.shap_value > 0


                                        return (

                                            <div
                                                key={index}
                                                className={
                                                    `shap-item ${
                                                        increasesChurn
                                                            ? 'shap-positive'
                                                            : 'shap-negative'
                                                    }`
                                                }
                                            >


                                                {/* FEATURE NAME */}

                                                <div className="shap-feature">

                                                    <strong>

                                                        {
                                                            formatFeatureName(
                                                                item.feature
                                                            )
                                                        }

                                                    </strong>

                                                </div>


                                                {/* SHAP VALUE */}

                                                <div className="shap-value">

                                                    {
                                                        item.shap_value > 0
                                                            ? '+'
                                                            : ''
                                                    }

                                                    {
                                                        item.shap_value.toFixed(4)
                                                    }

                                                </div>


                                                {/* IMPACT */}

                                                <div className="shap-impact">

                                                    {
                                                        increasesChurn
                                                            ? 'Increases churn risk'
                                                            : 'Decreases churn risk'
                                                    }

                                                </div>


                                            </div>

                                        )

                                    }
                                )}

                            </div>

                        </div>

                    </>

                )}

            </div>


            {/* =================================================
                AI RETENTION STRATEGY
            ================================================= */}

            <div className="customer360-strategy">

                <button
                    onClick={() => navigate(`/copilot/${customerId}`)}
                >

                    Generate AI Retention Strategy

                </button>

            </div>


        </div>

    )
}


export default Customer360