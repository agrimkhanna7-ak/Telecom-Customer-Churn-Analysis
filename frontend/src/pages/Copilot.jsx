import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'


function Copilot() {

    // Get customer ID from URL
    const { customerId } = useParams()


    // =====================================================
    // CUSTOMER INFORMATION
    // =====================================================

    const [customer, setCustomer] = useState(null)


    // =====================================================
    // SHAP INFORMATION
    // =====================================================

    const [shapData, setShapData] = useState(null)


    // =====================================================
    // GENERATED STRATEGY
    // =====================================================

    const [strategy, setStrategy] = useState('')


    // =====================================================
    // LOADING STATES
    // =====================================================

    const [loading, setLoading] = useState(true)

    const [generating, setGenerating] = useState(false)


    // =====================================================
    // ERROR
    // =====================================================

    const [error, setError] = useState('')



    // =====================================================
    // FETCH CUSTOMER + SHAP DATA
    // =====================================================

    useEffect(() => {

        setLoading(true)
        setError('')

        Promise.all([

            // ---------------------------------------------
            // CUSTOMER DATA
            // ---------------------------------------------

            fetch(
                `http://127.0.0.1:8000/api/customers/${customerId}`
            )
                .then((response) => {

                    if (!response.ok) {

                        throw new Error(
                            'Customer not found'
                        )

                    }

                    return response.json()

                }),


            // ---------------------------------------------
            // SHAP DATA
            // ---------------------------------------------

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

        ])

            .then(([customerData, shapResult]) => {

                setCustomer(customerData)

                setShapData(shapResult)

                setLoading(false)

            })

            .catch((error) => {

                console.error(error)

                setError(error.message)

                setLoading(false)

            })

    }, [customerId])



    // =====================================================
    // GENERATE AI RETENTION STRATEGY
    // =====================================================

    const generateStrategy = async () => {/*he async keyword is used because inside this function you will make an API request using await.*/ 

        // Make sure both datasets are available
        if (!customer || !shapData) {

            setError(
                'Customer or SHAP information is not available.'
            )

            return

        }


        // Start loading
        setGenerating(true)


        // Remove previous strategy
        setStrategy('')


        // Clear previous error
        setError('')


        try {

            // =================================================
            // PREPARE CUSTOMER + ML + SHAP INFORMATION
            // =================================================

            const customerData = {

                // Customer information
                customer_id:
                    customer.customerid,

                tenure_months:
                    customer.tenure_months,

                contract:
                    customer.contract,

                monthly_charges:
                    customer.monthly_charges,

                churn_status:
                    customer.churn_label,

                risk_tier:
                    customer.Risk_Tier,

                churn_probability:
                    shapData.model_churn_probability,

                churn_reason:
                    customer.churn_reason,


                // =================================================
                // SHAP INFORMATION
                // =================================================

                shap_features:
                    shapData.top_features

            }


            // =================================================
            // SEND TO FASTAPI
            // =================================================

            const response = await fetch(

                'http://127.0.0.1:8000/api/copilot',

                {

                    method: 'POST',

                    headers: {

                        'Content-Type':
                            'application/json'

                    },

                    body: JSON.stringify(
                        customerData
                    )

                }

            )


            // =================================================
            // CHECK RESPONSE
            // =================================================

            if (!response.ok) {

                throw new Error(
                    'Failed to generate retention strategy'
                )

            }


            // =================================================
            // CONVERT RESPONSE
            // =================================================

            const data =
                await response.json()


            // =================================================
            // STORE GEMINI RESPONSE
            // =================================================

            setStrategy(
                data.call_strategy
            )

        }


        catch (error) {

            console.error(error)

            setError(
                error.message
            )

        }


        finally {

            // Stop loading
            setGenerating(false)

        }

    }



    // =====================================================
    // CUSTOMER LOADING STATE
    // =====================================================

    if (loading) {

        return (

            <div className="copilot-page">

                <h1>
                    Loading Customer Intelligence...
                </h1>

            </div>

        )

    }



    // =====================================================
    // ERROR WHILE LOADING
    // =====================================================

    if (error && !customer) {

        return (

            <div className="copilot-page">

                <h1>
                    Unable to Load Copilot
                </h1>

                <p>
                    {error}
                </p>

            </div>

        )

    }



    // =====================================================
    // COPILOT PAGE
    // =====================================================

    return (

        <div className="copilot-page">


            {/* =================================================
                PAGE HEADER
            ================================================= */}

            <div className="copilot-header">

                <h1>
                    Churn Copilot
                </h1>

                <p>
                    AI-powered customer retention strategy
                </p>

            </div>



            {/* =================================================
                SELECTED CUSTOMER
            ================================================= */}

            <div className="copilot-customer">

                <h2>
                    Selected Customer
                </h2>

                <strong>
                    {customer.customerid}
                </strong>

            </div>



            {/* =================================================
                ML + SHAP SUMMARY
            ================================================= */}

            {shapData && (

                <div className="copilot-customer">

                    <h2>
                        ML & Explainability
                    </h2>


                    <p>

                        <strong>
                            Churn Probability:
                        </strong>

                        {' '}

                        {
                            (
                                shapData.model_churn_probability
                                * 100
                            ).toFixed(2)
                        }%

                    </p>


                    <p>

                        <strong>
                            ML Prediction:
                        </strong>

                        {' '}

                        {
                            shapData.model_prediction === 1
                                ? 'Likely to Churn'
                                : 'Likely to Stay'
                        }

                    </p>


                    <p>

                        <strong>
                            SHAP Drivers:
                        </strong>

                        {' '}

                        {shapData.top_features.length}
                        {' '}
                        features provided to Gemini

                    </p>

                </div>

            )}



            {/* =================================================
                GENERATE STRATEGY BUTTON
            ================================================= */}

            <div className="copilot-action">

                <button

                    onClick={generateStrategy}

                    disabled={
                        generating ||
                        !shapData
                    }

                >

                    {
                        generating
                            ? 'Generating Strategy...'
                            : 'Generate AI Retention Strategy'
                    }

                </button>

            </div>



            {/* =================================================
                LOADING MESSAGE
            ================================================= */}

            {generating && (

                <div className="strategy-loading">

                    <div className="loading-spinner"></div>

                    <p>

                        Analyzing customer profile,
                        ML prediction and SHAP drivers
                        to generate a personalized
                        retention strategy...

                    </p>

                </div>

            )}



            {/* =================================================
                ERROR WHILE GENERATING
            ================================================= */}

            {error && customer && !generating && (

                <div className="strategy-error">

                    <p>
                        {error}
                    </p>

                </div>

            )}



            {/* =================================================
                GENERATED STRATEGY
            ================================================= */}

            {strategy && !generating && (

                <div className="strategy-card">

                    <h2>
                        Retention Call Strategy
                    </h2>


                    <div className="strategy-content">

                        <ReactMarkdown>

                            {strategy}

                        </ReactMarkdown>

                    </div>

                </div>

            )}


        </div>

    )

}


export default Copilot