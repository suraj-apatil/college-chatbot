/**
 * Netlify Serverless Function for S.E.A College Assistant Feedback
 * Delivers feedback to the server-configured email destination.
 */

const CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Content-Type": "application/json"
};

const DEST_EMAIL = (process.env.FEEDBACK_EMAIL || "").trim();

function emailDispatchError() {
    return {
        statusCode: 502,
        headers: CORS_HEADERS,
        body: JSON.stringify({
            error: "Feedback could not be emailed. Please try again later."
        })
    };
}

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

    if (payload === null || typeof payload !== "object" || Array.isArray(payload)) {
        return {
            statusCode: 400,
            headers: CORS_HEADERS,
            body: JSON.stringify({ error: "Invalid feedback data" })
        };
    }

    const rating = Number(payload.rating);
    const message = typeof payload.message === "string" ? payload.message.trim() : "";
    const category = typeof payload.category === "string" ? payload.category.trim() : "General";
    const name = typeof payload.name === "string" ? payload.name.trim() : "Anonymous";

    if (!Number.isInteger(rating) || rating < 1 || rating > 5) {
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

    if (!DEST_EMAIL) {
        return {
            statusCode: 503,
            headers: CORS_HEADERS,
            body: JSON.stringify({
                error: "Feedback email delivery is not configured."
            })
        };
    }

    let response;
    try {
        const emailPayload = {
            _subject: `New SEACET Chatbot Feedback (Rating: ${rating}/5)`,
            Rating: `${rating} out of 5 stars`,
            Category: category,
            Message: message,
            Submitted_By: name,
            Timestamp: new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })
        };

        response = await fetch(`https://formsubmit.co/ajax/${DEST_EMAIL}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "SEACET-Serverless-Feedback/1.0"
            },
            body: JSON.stringify(emailPayload)
        });
    } catch (err) {
        console.error("Feedback email dispatch failed:", err);
        return emailDispatchError();
    }

    if (!response.ok) {
        console.error("Feedback email provider returned status:", response.status);
        return emailDispatchError();
    }

    let dispatchResult;
    try {
        dispatchResult = await response.json();
    } catch (err) {
        console.error("Feedback email provider returned invalid JSON:", err);
        return emailDispatchError();
    }

    if (
        dispatchResult === null ||
        typeof dispatchResult !== "object" ||
        (dispatchResult.success !== true && dispatchResult.success !== "true")
    ) {
        console.error("Feedback email provider rejected the submission.");
        return emailDispatchError();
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
