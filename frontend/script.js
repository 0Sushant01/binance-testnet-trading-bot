document.addEventListener("DOMContentLoaded", () => {
    const orderForm = document.getElementById("order-form");
    const orderTypeSelect = document.getElementById("orderType");
    const priceInput = document.getElementById("price");
    
    const responseArea = document.getElementById("response-area");
    const responseContent = document.getElementById("response-content");
    const errorArea = document.getElementById("error-area");
    const errorContent = document.getElementById("error-content");

    // Toggle price input based on selected order type
    orderTypeSelect.addEventListener("change", () => {
        if (orderTypeSelect.value === "MARKET") {
            priceInput.disabled = true;
            priceInput.value = "";
            priceInput.placeholder = "Disabled for MARKET";
            priceInput.required = false;
        } else {
            priceInput.disabled = false;
            priceInput.placeholder = "e.g. 90000";
            priceInput.required = true;
        }
    });

    // Form submission handler
    orderForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        // Clear previous messages
        responseArea.style.display = "none";
        errorArea.style.display = "none";

        const symbol = document.getElementById("symbol").value.trim();
        const side = document.getElementById("side").value;
        const orderType = orderTypeSelect.value;
        const quantity = parseFloat(document.getElementById("quantity").value);
        const price = orderType === "LIMIT" ? parseFloat(priceInput.value) : null;

        const payload = {
            symbol: symbol,
            side: side,
            orderType: orderType,
            quantity: quantity,
            price: price
        };

        try {
            const res = await fetch("/api/orders", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            const data = await res.json();

            if (res.ok && data.success) {
                // Success: display format matching API output
                responseContent.textContent = JSON.stringify(data, null, 2);
                responseArea.style.display = "block";
            } else {
                // Error: handle both FastAPI validation error lists and direct error messages
                const errMsg = data.detail ? (typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail, null, 2)) : JSON.stringify(data, null, 2);
                errorContent.textContent = errMsg;
                errorArea.style.display = "block";
            }
        } catch (err) {
            errorContent.textContent = `Network Error: Could not connect to API server. (${err})`;
            errorArea.style.display = "block";
        }
    });
});
