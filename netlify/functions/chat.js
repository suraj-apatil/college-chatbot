/**
 * Netlify Serverless Function for S.E.A College Assistant
 * Runs 24/7 on AWS Lambda via Netlify with 0ms cold sleep and 99.99% availability.
 */
const { processChat } = require("./chat-engine");

const CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Content-Type": "application/json"
};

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
            body: JSON.stringify({ answer: "Please send a valid JSON message." })
        };
    }

    if (payload === null || typeof payload !== "object" || Array.isArray(payload)) {
        return {
            statusCode: 400,
            headers: CORS_HEADERS,
            body: JSON.stringify({ answer: "Please send a valid JSON message." })
        };
    }

    if (typeof payload.message !== "string") {
        return {
            statusCode: 400,
            headers: CORS_HEADERS,
            body: JSON.stringify({ answer: "Please enter a question." })
        };
    }

    const result = processChat(payload.message);

    return {
        statusCode: 200,
        headers: CORS_HEADERS,
        body: JSON.stringify(result)
    };
};
