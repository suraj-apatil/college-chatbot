/**
 * Netlify Serverless Function for S.E.A College Assistant Feedback
 * Delivers user feedback and ratings securely to sp7153889@gmail.com.
 * The destination email is completely hidden from the client browser.
 */

const CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Content-Type": "application/json"
};

const DEST_EMAIL = "sp7153889@gmail.com";

exports.handler = async function (event) {
    if (event.httpMethod === "OPTIONS") {
        return {
            statusCode: 200,
            headers: CORS_HEADERS,
            body: ""
        };
    }

    if (event.httpMethod !== "POST") {
        return {
            statusCode: 405,
            headers: CORS_HEADERS,
            body: JSON.stringify({ error: "Method not allowed. Use POST." })
        };
    }

    let payload;
    try {
        payload = event.body ? JSON.parse(event.body) : {};
    } catch (err) {
        return {
            statusCode: 400,
            headers: CORS_HEADERS,
            body: JSON.stringify({ error: "Invalid JSON format" })
        };
    }

    const rating = parseInt(payload.rating, 10);
    const message = typeof payload.message === "string" ? payload.message.trim() : "";
    const category = typeof payload.category === "string" ? payload.category.trim() : "General";
    const name = typeof payload.name === "string" ? payload.name.trim() : "Anonymous";

    if (isNaN(rating) || rating < 1 || rating > 5) {
        return {
            statusCode: 400,
            headers: CORS_HEADERS,
            body: JSON.stringify({ error: "Please provide a rating between 1 and 5" })
        };
    }

    if (!message) {
        return {
            statusCode: 400,
            headers: CORS_HEADERS,
            body: JSON.stringify({ error: "Please enter your feedback message" })
        };
    }

    // Server-to-server dispatch to FormSubmit
    try {
        const emailPayload = {
            _subject: `New SEACET Chatbot Feedback (Rating: ${rating}/5)`,
            Rating: `${rating} out of 5 stars`,
            Category: category,
            Message: message,
            Submitted_By: name,
            Timestamp: new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })
        };

        await fetch(`https://formsubmit.co/ajax/${DEST_EMAIL}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "SEACET-Serverless-Feedback/1.0"
            },
            body: JSON.stringify(emailPayload)
        });
    } catch (err) {
        console.error("Error dispatching feedback email:", err);
    }

    return {
        statusCode: 200,
        headers: CORS_HEADERS,
        body: JSON.stringify({
            status: "success",
            message: "Thank you! Your feedback has been received."
        })
    };
};
