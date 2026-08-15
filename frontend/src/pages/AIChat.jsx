import { useState } from 'react'


function AIChat() {

    // Store chat messages
    const [messages, setMessages] = useState([
        {
            role: 'assistant',
            content:
                'Hello! I am your ChurnIQ AI Assistant. Ask me anything about your telecom customer data, churn, risk, or customer behavior.'
        }
    ])


    // Store input
    const [input, setInput] = useState('')


    // Loading state
    const [loading, setLoading] = useState(false)


    // Send message
    const handleSend = async () => {

        // Don't send empty message
        if (!input.trim() || loading) {
            return
        }


        const userQuestion = input.trim()


        // Add user message to chat
        setMessages((previousMessages) => [

            ...previousMessages,

            {
                role: 'user',
                content: userQuestion
            }

        ])


        // Clear input
        setInput('')


        // Start loading
        setLoading(true)


        try {

            // Call FastAPI
            const response = await fetch(
                'http://127.0.0.1:8000/api/chat',
                {
                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify({
                        message: userQuestion
                    })
                }
            )


            // Check response
            if (!response.ok) {

                throw new Error(
                    'Failed to get response from AI'
                )

            }


            // Convert response to JSON
            const data = await response.json()


            // Add AI response
            setMessages((previousMessages) => [

                ...previousMessages,

                {
                    role: 'assistant',
                    content: data.answer
                }

            ])


        } catch (error) {

            console.error(error)


            // Show error inside chat
            setMessages((previousMessages) => [

                ...previousMessages,

                {
                    role: 'assistant',
                    content:
                        'Sorry, I could not connect to the ChurnIQ backend. Please make sure the FastAPI server is running.'
                }

            ])

        } finally {

            // Stop loading
            setLoading(false)

        }

    }


    // Enter key
    const handleKeyDown = (event) => {

        if (
            event.key === 'Enter' &&
            !event.shiftKey
        ) {

            event.preventDefault()

            handleSend()

        }

    }


    // Suggested questions
    const suggestedQuestions = [

        'What is the overall churn rate?',

        'Which contract type has the highest churn?',

        'How many customers are high risk?',

        'Which tenure group has the highest churn?'

    ]


    return (

        <div className="ai-chat-page">


            {/* =========================================
                HEADER
            ========================================= */}

            <div className="ai-chat-header">

                <h1>
                    AI Churn Assistant
                </h1>

                <p>
                    Ask questions about your telecom customer data
                </p>

            </div>


            {/* =========================================
                CHAT CONTAINER
            ========================================= */}

            <div className="ai-chat-container">


                {/* =====================================
                    CHAT MESSAGES
                ===================================== */}

                <div className="ai-chat-messages">

                    {messages.map(
                        (message, index) => (

                            <div
                                key={index}
                                className={
                                    message.role === 'user'
                                        ? 'chat-message user-message'
                                        : 'chat-message assistant-message'
                                }
                            >

                                <div className="chat-message-role">

                                    {message.role === 'user'
                                        ? 'You'
                                        : 'ChurnIQ AI'}

                                </div>


                                <div className="chat-message-content">

                                    {message.content}

                                </div>

                            </div>

                        )
                    )}


                    {/* Loading message */}

                    {loading && (

                        <div className="chat-message assistant-message">

                            <div className="chat-message-role">

                                ChurnIQ AI

                            </div>

                            <div className="chat-message-content">

                                Analyzing your telecom data...

                            </div>

                        </div>

                    )}

                </div>


                {/* =====================================
                    SUGGESTED QUESTIONS
                ===================================== */}

                <div className="ai-chat-suggestions">

                    <h3>
                        Try asking
                    </h3>


                    <div className="suggestion-list">

                        {suggestedQuestions.map(
                            (question, index) => (

                                <button
                                    key={index}
                                    onClick={() =>
                                        setInput(question)
                                    }
                                >

                                    {question}

                                </button>

                            )
                        )}

                    </div>

                </div>


                {/* =====================================
                    INPUT
                ===================================== */}

                <div className="ai-chat-input-container">

                    <input
                        type="text"
                        value={input}
                        placeholder="Ask a question about your customers..."
                        onChange={(event) =>
                            setInput(event.target.value)
                        }
                        onKeyDown={handleKeyDown}
                    />


                    <button
                        onClick={handleSend}
                        disabled={loading}
                    >

                        {loading
                            ? 'Thinking...'
                            : 'Send'}

                    </button>

                </div>


            </div>

        </div>

    )

}


export default AIChat