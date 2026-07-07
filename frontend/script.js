/**
 * Frontend logic for the Binance Futures Trading Bot.
 *
 * Handles:
 *  - Toggling the price field based on order type (MARKET disables it).
 *  - Submitting the order form via POST /api/orders.
 *  - Displaying the request summary, success, or error response.
 */

const form = document.getElementById("order-form");
const orderTypeSelect = document.getElementById("orderType");
const priceInput = document.getElementById("price");
const submitBtn = document.getElementById("submit-btn");
const summarySection = document.getElementById("summary-section");
const orderSummary = document.getElementById("order-summary");
const responseSection = document.getElementById("response-section");
const responseTitle = document.getElementById("response-title");
const responseBody = document.getElementById("response-body");

// Toggle price field when order type changes
orderTypeSelect.addEventListener("change", function () {
    if (this.value === "MARKET") {
        priceInput.disabled = true;
        priceInput.value = "";
        priceInput.placeholder = "Disabled for MARKET";
    } else {
        priceInput.disabled = false;
        priceInput.placeholder = "e.g. 90000";
    }
});

// Reset handler — hide response sections
form.addEventListener("reset", function () {
    summarySection.style.display = "none";
    responseSection.style.display = "none";
    priceInput.disabled = true;
    priceInput.placeholder = "Disabled for MARKET";
});

// Submit handler
form.addEventListener("submit", async function (e) {
    e.preventDefault();

    const symbol = document.getElementById("symbol").value.trim().toUpperCase();
    const side = document.getElementById("side").value;
    const orderType = orderTypeSelect.value;
    const quantity = parseFloat(document.getElementById("quantity").value);
    const price = orderType === "LIMIT" ? parseFloat(priceInput.value) : null;

    // Build request payload
    const payload = { symbol, side, orderType, quantity, price };

    // Show order summary
    summarySection.style.display = "block";
    orderSummary.textContent =
        `Symbol   : ${symbol}\n` +
        `Side     : ${side}\n` +
        `Type     : ${orderType}\n` +
        `Quantity : ${quantity}\n` +
        `Price    : ${price !== null ? price : "-"}`;

    // Clear previous response
    responseSection.style.display = "none";

    // Disable submit while processing
    submitBtn.disabled = true;
    submitBtn.textContent = "Placing Order...";

    try {
        const res = await fetch("/api/orders", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        const data = await res.json();

        responseSection.style.display = "block";

        if (res.ok && data.success) {
            responseTitle.textContent = "✓ Success";
            responseTitle.className = "success-title";
            responseBody.textContent =
                `Order ID      : ${data.orderId}\n` +
                `Symbol        : ${data.symbol}\n` +
                `Side          : ${data.side}\n` +
                `Type          : ${data.type}\n` +
                `Status        : ${data.status}\n` +
                `Executed Qty  : ${data.executedQty}\n` +
                `Original Qty  : ${data.origQty}\n` +
                `Average Price : ${data.avgPrice}\n` +
                `Time          : ${data.time}`;
        } else {
            responseTitle.textContent = "✗ Error";
            responseTitle.className = "error-title";
            responseBody.textContent = data.detail || JSON.stringify(data, null, 2);
        }
    } catch (err) {
        responseSection.style.display = "block";
        responseTitle.textContent = "✗ Error";
        responseTitle.className = "error-title";
        responseBody.textContent = "Network error: Could not reach the server.";
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Place Order";
    }
});
