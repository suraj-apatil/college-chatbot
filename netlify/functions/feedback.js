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

const API_KEY = (process.env.RESEND_API_KEY || "").trim();
const DEST_EMAIL = (process.env.FEEDBACK_EMAIL || "").trim();
const FROM_EMAIL = (
    process.env.FEEDBACK_FROM || "SEACET Assistant <onboarding@resend.dev>"
).trim();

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

    if (!API_KEY || !DEST_EMAIL) {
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
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 8000);
        const emailPayload = {
            from: FROM_EMAIL,
            to: [DEST_EMAIL],
            subject: `New SEACET Chatbot Feedback (Rating: ${rating}/5)`,
            text: [
                `Rating: ${rating} out of 5 stars`,
                `Category: ${category}`,
                `Submitted by: ${name}`,
                `Received: ${new Date().toISOString()}`,
                "",
                "Message:",
                message
            ].join("\n")
        };

        try {
            response = await fetch("https://api.resend.com/emails", {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${API_KEY}`,
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(emailPayload),
                signal: controller.signal
            });
        } finally {
            clearTimeout(timeout);
        }
    } catch (err) {
        console.error("Resend email dispatch failed:", err);
        return emailDispatchError();
    }

    if (!response.ok) {
        console.error("Resend returned status:", response.status);
        return emailDispatchError();
    }

    let dispatchResult;
    try {
        dispatchResult = await response.json();
    } catch (err) {
        console.error("Resend returned invalid JSON:", err);
        return emailDispatchError();
    }

    if (
        dispatchResult === null ||
        typeof dispatchResult !== "object" ||
        typeof dispatchResult.id !== "string" ||
        !dispatchResult.id
    ) {
        console.error("Resend did not confirm the email submission.");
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
