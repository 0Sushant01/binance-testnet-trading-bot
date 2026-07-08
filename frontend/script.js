// Global error catcher to display runtime errors on the page for debugging
window.onerror = function(message, source, lineno, colno, error) {
    const content = document.getElementById("content");
    if (content) {
        content.innerHTML = `
            <div style="background-color: #ffdddd; color: #990000; border: 1px solid #ff0000; padding: 15px; border-radius: 4px; margin-top: 10px; font-family: monospace;">
                <strong>JS Runtime Error:</strong> ${message}<br>
                at ${source}:${lineno}:${colno}<br>
                ${error ? error.stack : ""}
            </div>
        `;
    }
    return false;
};

// ── Application Initialization & Lifecycle ──────
function initializeApp() {
    clearContent();
    registerEventListeners();
}

function init() {
    initializeApp();
}

function registerEventListeners() {
    const tabBtns = document.querySelectorAll(".tab-btn");

    tabBtns.forEach(btn => {
        // Prevent duplicate listener binding by ensuring clean listener mapping
        btn.removeEventListener("click", handleTabClick);
        btn.addEventListener("click", handleTabClick);
    });
}

function handleTabClick(e) {
    const btn = e.currentTarget;
    const targetTab = btn.getAttribute("data-tab");
    
    // Toggle active classes on tab buttons
    const tabBtns = document.querySelectorAll(".tab-btn");
    tabBtns.forEach(b => b.classList.remove("active"));
    btn.classList.add("active");

    // Route navigation requests using exact required function names
    if (targetTab === "dashboard") {
        showDashboard();
    } else if (targetTab === "place-order") {
        showOrderPage();
    } else if (targetTab === "positions") {
        showPositionsPage();
    } else if (targetTab === "open-orders") {
        showOpenOrdersPage();
    } else if (targetTab === "trade-history") {
        showTradeHistoryPage("BTCUSDT");
    } else if (targetTab === "account") {
        showAccountPage();
    }
}

// ── Render Utilities ─────────────────────────────
function render(html) {
    const content = document.getElementById("content");
    if (content) {
        content.innerHTML = html;
    }
}

function clearContent() {
    render(`
        <div class="welcome-box" style="text-align: center; padding: 40px 20px;">
            <h3>Welcome to the Binance Futures Trading Terminal</h3>
            <p style="color: #7f8c8d; font-size: 14px;">Select a tab above to load live Binance Futures Testnet data or execute trades.</p>
        </div>
    `);
}

function renderLoading(message = "Loading...") {
    render(`<div style="text-align: center; padding: 40px; font-weight: bold; color: #7f8c8d;">${message}</div>`);
}

function renderError(message) {
    render(`
        <div style="text-align: center; padding: 40px; color: #e74c3c;">
            <h3 style="margin-bottom: 10px;">Unable to load data.</h3>
            <p style="font-size: 13px; color: #7f8c8d; margin-bottom: 5px;">Backend Offline. API Error.</p>
            <p style="font-size: 11px; font-family: monospace; color: #95a5a6; margin-top: 15px;">Details: ${message}</p>
        </div>
    `);
}

function renderTable(headers, rows) {
    return `
        <div class="table-container">
            <table class="data-table">
                <thead>
                    <tr>
                        ${headers.map(h => `<th>${h}</th>`).join('')}
                    </tr>
                </thead>
                <tbody>
                    ${rows}
                </tbody>
            </table>
        </div>
    `;
}

// ── Dynamic Views ────────────────────────────────

// 1. Dashboard Page
async function showDashboard() {
    renderLoading("Loading Dashboard...");
    try {
        const [healthRes, accRes, posRes, ordersRes] = await Promise.all([
            fetch("/health"),
            fetch("/api/account"),
            fetch("/api/positions"),
            fetch("/api/open-orders")
        ]);

        if (!healthRes.ok || !accRes.ok || !posRes.ok || !ordersRes.ok) {
            throw new Error("One or more server requests returned an error status.");
        }

        const health = await healthRes.json();
        const acc = await accRes.json();
        const positions = await posRes.json();
        const orders = await ordersRes.json();

        const statusText = health.status === "ok" ? "Connected (Binance Futures Testnet)" : "Unhealthy";
        const statusColor = health.status === "ok" ? "green" : "red";
        const pnlColor = acc.totalUnrealizedPnL > 0 ? "green" : (acc.totalUnrealizedPnL < 0 ? "red" : "inherit");

        render(`
            <h3>Dashboard Overview</h3>
            <div class="data-group" style="border-left: 4px solid #3498db; padding-left: 15px;">
                <div><strong>Wallet Balance:</strong> ${acc.walletBalance.toFixed(2)} USDT</div>
                <div><strong>Available Balance:</strong> ${acc.availableBalance.toFixed(2)} USDT</div>
                <div><strong>Margin Balance:</strong> ${acc.totalMarginBalance.toFixed(2)} USDT</div>
                <div><strong>Total Unrealized PnL:</strong> <span style="color: ${pnlColor}; font-weight: bold;">${acc.totalUnrealizedPnL.toFixed(2)} USDT</span></div>
            </div>
            
            <h3>Active Positions</h3>
            <div class="data-group" style="border-left: 4px solid #2ecc71; padding-left: 15px;">
                <div><strong>Open Positions Count:</strong> ${positions.length}</div>
            </div>

            <h3>Active Orders</h3>
            <div class="data-group" style="border-left: 4px solid #e67e22; padding-left: 15px;">
                <div><strong>Open Orders Count:</strong> ${orders.length}</div>
            </div>

            <h3>Terminal Info</h3>
            <div class="data-group" style="border-left: 4px solid #95a5a6; padding-left: 15px;">
                <div><strong>Server Status:</strong> <span style="color: ${statusColor}; font-weight: bold;">${statusText}</span></div>
                <div><strong>Last Refresh:</strong> ${new Date().toLocaleTimeString()}</div>
            </div>
            
            <button type="button" class="refresh-btn" id="dash-refresh-btn">Refresh Data</button>
        `);

        // Bind dashboard-only refresh event listener dynamically (no inline onclick attributes)
        document.getElementById("dash-refresh-btn").addEventListener("click", showDashboard);

    } catch (err) {
        renderError(err.message || err);
    }
}

// 2. Place Order Form View
function showOrderPage() {
    render(`
        <h3>Place New Order</h3>
        <form id="order-form" style="max-width: 500px; background: #fafbfc; padding: 20px; border-radius: 6px; border: 1px solid #e2e8f0;">
            <div class="form-group">
                <label for="symbol">Symbol</label>
                <input type="text" id="symbol" placeholder="e.g. BTCUSDT" value="BTCUSDT" required>
            </div>

            <div class="form-group">
                <label for="side">Side</label>
                <select id="side" required>
                    <option value="BUY">BUY</option>
                    <option value="SELL">SELL</option>
                </select>
            </div>

            <div class="form-group">
                <label for="orderType">Order Type</label>
                <select id="orderType" required>
                    <option value="MARKET">MARKET</option>
                    <option value="LIMIT">LIMIT</option>
                </select>
            </div>

            <div class="form-group">
                <label for="quantity">Quantity</label>
                <input type="number" id="quantity" step="any" placeholder="e.g. 0.001" required>
            </div>

            <div class="form-group">
                <label for="price">Price</label>
                <input type="number" id="price" step="any" placeholder="Disabled for MARKET" disabled>
            </div>

            <button type="submit" id="submit-btn">Submit Order</button>
        </form>

        <div id="response-area" class="result-box success" style="display: none; margin-top: 20px;">
            <h3>Order Summary</h3>
            <pre id="response-content"></pre>
        </div>

        <div id="error-area" class="result-box error" style="display: none; margin-top: 20px;">
            <h3>Error Details</h3>
            <pre id="error-content"></pre>
        </div>
    `);

    const orderForm = document.getElementById("order-form");
    const orderTypeSelect = document.getElementById("orderType");
    const priceInput = document.getElementById("price");
    const responseArea = document.getElementById("response-area");
    const responseContent = document.getElementById("response-content");
    const errorArea = document.getElementById("error-area");
    const errorContent = document.getElementById("error-content");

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

    orderForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        responseArea.style.display = "none";
        errorArea.style.display = "none";

        const payload = {
            symbol: document.getElementById("symbol").value.trim().toUpperCase(),
            side: document.getElementById("side").value,
            orderType: orderTypeSelect.value,
            quantity: parseFloat(document.getElementById("quantity").value),
            price: orderTypeSelect.value === "LIMIT" ? parseFloat(priceInput.value) : null
        };

        try {
            const res = await fetch("/api/orders", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const data = await res.json();

            if (res.ok && data.success) {
                responseContent.textContent = 
                    `Order ID      : ${data.orderId}\n` +
                    `Status        : ${data.status}\n` +
                    `Executed Qty  : ${data.executedQty}\n` +
                    `Average Price : ${data.avgPrice}`;
                responseArea.style.display = "block";
                
                // Automatically refresh relevant views (Dashboard, Positions, Open Orders) after 1.5 seconds
                setTimeout(() => {
                    alert("Order placed successfully. Returning to Dashboard.");
                    const dashBtn = document.querySelector('.tab-btn[data-tab="dashboard"]');
                    if (dashBtn) dashBtn.click();
                }, 1500);

            } else {
                const errMsg = data.detail ? (typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail, null, 2)) : JSON.stringify(data, null, 2);
                errorContent.textContent = errMsg;
                errorArea.style.display = "block";
            }
        } catch (err) {
            errorContent.textContent = `Network Error: Could not connect to API server. (${err})`;
            errorArea.style.display = "block";
        }
    });
}

// 3. Positions Tab
async function showPositionsPage() {
    renderLoading("Loading Positions...");
    try {
        const res = await fetch("/api/positions");
        if (!res.ok) {
            throw new Error("Server returned an error when fetching open positions.");
        }
        const positions = await res.json();

        if (positions.length === 0) {
            render(`
                <h3>Active Risk Positions</h3>
                <div style="text-align: center; font-weight: bold; padding: 40px; color: #7f8c8d; border: 1px dashed #e2e8f0; border-radius: 4px; background: #f8fafc;">
                    No Open Positions
                </div>
            `);
            return;
        }

        let tbodyRows = "";
        positions.forEach(pos => {
            const pnl = pos.unrealizedPnL;
            const pnlColor = pnl > 0 ? "green" : (pnl < 0 ? "red" : "inherit");
            tbodyRows += `
                <tr>
                    <td><strong>${pos.symbol}</strong></td>
                    <td style="color: ${pos.positionSide === "LONG" ? "green" : "red"}; font-weight: bold;">${pos.positionSide}</td>
                    <td>${pos.quantity}</td>
                    <td>${pos.entryPrice.toFixed(2)}</td>
                    <td>${pos.markPrice.toFixed(2)}</td>
                    <td style="color: ${pnlColor}; font-weight: bold;">${pnl.toFixed(2)} USDT</td>
                    <td style="color: ${pnlColor}; font-weight: bold;">${pos.roi.toFixed(2)}%</td>
                    <td>${pos.leverage}x</td>
                    <td><button class="close-pos-btn" data-symbol="${pos.symbol}">Close Position</button></td>
                </tr>
            `;
        });

        const headers = [
            "Symbol", "Side", "Quantity", "Entry Price", "Mark Price", 
            "PnL", "ROI", "Leverage", "Action"
        ];
        
        render(`
            <h3>Active Risk Positions</h3>
            ${renderTable(headers, tbodyRows)}
        `);

        // Bind Close Position Button click listeners dynamically
        document.querySelectorAll(".close-pos-btn").forEach(btn => {
            btn.addEventListener("click", () => {
                const symbol = btn.getAttribute("data-symbol");
                closePositionTrigger(symbol);
            });
        });

    } catch (err) {
        renderError(err.message || err);
    }
}

async function closePositionTrigger(symbol) {
    if (!confirm(`Are you sure you want to close position for ${symbol}?`)) {
        return;
    }

    try {
        const res = await fetch("/api/positions/close", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ symbol: symbol })
        });

        const data = await res.json();

        if (res.ok && data.success) {
            alert(`Successfully closed position for ${symbol}.`);
            // Automatically refresh Positions and Dashboard
            showPositionsPage();
        } else {
            alert(`Error closing position: ${data.message || JSON.stringify(data)}`);
            showPositionsPage();
        }
    } catch (err) {
        alert(`Network Error closing position: ${err}`);
        showPositionsPage();
    }
}

// 4. Open Orders Tab
async function showOpenOrdersPage() {
    renderLoading("Loading Open Orders...");
    try {
        const res = await fetch("/api/open-orders");
        if (!res.ok) {
            throw new Error("Server returned an error when fetching open orders.");
        }
        const orders = await res.json();

        if (orders.length === 0) {
            render(`
                <h3>Current Open Orders</h3>
                <div style="text-align: center; font-weight: bold; padding: 40px; color: #7f8c8d; border: 1px dashed #e2e8f0; border-radius: 4px; background: #f8fafc;">
                    No Open Orders
                </div>
            `);
            return;
        }

        let tbodyRows = "";
        orders.forEach(o => {
            tbodyRows += `
                <tr>
                    <td>${o.orderId}</td>
                    <td><strong>${o.symbol}</strong></td>
                    <td style="color: ${o.side === "BUY" ? "green" : "red"}; font-weight: bold;">${o.side}</td>
                    <td>${o.type}</td>
                    <td>${o.price.toFixed(2)}</td>
                    <td>${o.quantity}</td>
                    <td>${o.status}</td>
                    <td>${new Date(o.time).toLocaleString()}</td>
                </tr>
            `;
        });

        const headers = ["Order ID", "Symbol", "Side", "Type", "Price", "Quantity", "Status", "Time"];

        render(`
            <h3>Current Open Orders</h3>
            ${renderTable(headers, tbodyRows)}
        `);

    } catch (err) {
        renderError(err.message || err);
    }
}

// 5. Trade History Tab
async function showTradeHistoryPage(symbol = "BTCUSDT") {
    renderLoading("Loading Trade History...");
    try {
        const res = await fetch(`/api/trades/${symbol}`);
        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || "Failed to fetch trades");
        }
        const trades = await res.json();

        let tbodyRows = "";
        if (trades.length === 0) {
            tbodyRows = `<tr><td colspan="7" style="text-align: center; padding: 20px;">No executed trades found for ${symbol}.</td></tr>`;
        } else {
            trades.slice(-20).reverse().forEach(t => {
                const pnl = parseFloat(t.realizedPnl || 0.0);
                const pnlColor = pnl > 0 ? "green" : (pnl < 0 ? "red" : "inherit");
                tbodyRows += `
                    <tr>
                        <td>${new Date(t.time).toLocaleString()}</td>
                        <td><strong>${t.symbol}</strong></td>
                        <td style="color: ${t.buyer ? "green" : "red"}; font-weight: bold;">${t.buyer ? "BUY" : "SELL"}</td>
                        <td>${parseFloat(t.price).toFixed(2)}</td>
                        <td>${t.qty}</td>
                        <td>${t.commission} ${t.commissionAsset}</td>
                        <td style="color: ${pnlColor}; font-weight: bold;">${pnl.toFixed(2)} USDT</td>
                    </tr>
                `;
            });
        }

        const headers = ["Time", "Symbol", "Side", "Price", "Quantity", "Commission", "Realized PnL"];

        render(`
            <h3>Trade History</h3>
            <div class="search-box" style="margin-bottom: 15px; display: flex; gap: 8px;">
                <input type="text" id="trade-history-symbol" value="${symbol}" placeholder="e.g. BTCUSDT" style="max-width: 200px;">
                <button type="button" id="search-trades-btn">Search Symbol</button>
            </div>
            ${renderTable(headers, tbodyRows)}
        `);

        // Bind history symbol search event listener dynamically
        document.getElementById("search-trades-btn").addEventListener("click", () => {
            const symInput = document.getElementById("trade-history-symbol");
            const targetSym = symInput.value.trim().toUpperCase();
            if (targetSym) {
                showTradeHistoryPage(targetSym);
            } else {
                alert("Please enter a valid symbol.");
            }
        });

    } catch (err) {
        renderError(err.message || err);
    }
}

// 6. Account Tab
async function showAccountPage() {
    renderLoading("Loading Account details...");
    try {
        const res = await fetch("/api/account");
        if (!res.ok) {
            throw new Error("Server returned an error when fetching account summary.");
        }
        const data = await res.json();
        const pnlColor = data.totalUnrealizedPnL > 0 ? "green" : (data.totalUnrealizedPnL < 0 ? "red" : "inherit");

        render(`
            <h3>Margin Account Details</h3>
            <div class="data-list" style="background: #fafbfc; padding: 20px; border-radius: 6px; border: 1px solid #e2e8f0;">
                <div class="data-row"><span>Wallet Balance:</span> <span>${data.walletBalance.toFixed(2)} USDT</span></div>
                <div class="data-row"><span>Available Balance:</span> <span>${data.availableBalance.toFixed(2)} USDT</span></div>
                <div class="data-row"><span>Margin Balance:</span> <span>${data.totalMarginBalance.toFixed(2)} USDT</span></div>
                <div class="data-row"><span>Cross Wallet Balance:</span> <span>${data.crossWalletBalance.toFixed(2)} USDT</span></div>
                <div class="data-row"><span>Maintenance Margin:</span> <span>${data.totalMaintenanceMargin.toFixed(2)} USDT</span></div>
                <div class="data-row"><span>Initial Margin:</span> <span>${data.totalInitialMargin.toFixed(2)} USDT</span></div>
                <div class="data-row"><span>Total Unrealized PnL:</span> <span style="color: ${pnlColor}; font-weight: bold;">${data.totalUnrealizedPnL.toFixed(2)} USDT</span></div>
            </div>
        `);
    } catch (err) {
        renderError(err.message || err);
    }
}

// Global exposure of functions for backward compatibility/automated test harnesses
window.initializeApp = initializeApp;
window.registerEventListeners = registerEventListeners;

// Expose exact function names for both showXXXPage and old showXXX variants
window.showDashboard = showDashboard;
window.showOrderPage = showOrderPage;
window.showPositionsPage = showPositionsPage;
window.showOpenOrdersPage = showOpenOrdersPage;
window.showTradeHistoryPage = showTradeHistoryPage;
window.showAccountPage = showAccountPage;

// Old function aliases to ensure absolute backwards compatibility
window.loadDashboard = showDashboard;
window.loadOrderPage = showOrderPage;
window.loadPositions = showPositionsPage;
window.showPositions = showPositionsPage;
window.loadOpenOrders = showOpenOrdersPage;
window.showOpenOrders = showOpenOrdersPage;
window.showOrders = showOpenOrdersPage;
window.loadTradeHistory = showTradeHistoryPage;
window.showTradeHistory = showTradeHistoryPage;
window.showTrades = showTradeHistoryPage;
window.loadAccount = showAccountPage;
window.showAccount = showAccountPage;

window.render = render;
window.renderTable = renderTable;

// Safe wrapper check for DOM initialization
if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
} else {
    init();
}
