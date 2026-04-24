const BACKEND_URL = "https://fabulous-wifi-directed.ngrok-free.dev";

let selectedOrder = null;


// ---------- Fetch Orders ----------
async function fetchOrders() {
  const res = await fetch(`${BACKEND_URL}/orders`, {
  method: "GET",
  headers: {
    "ngrok-skip-browser-warning": "true"
  }
});
  const data = await res.json();
  return data.orders;
}


// ---------- Image Mapping ----------
function getImage(item) {
  return `images/${item.toLowerCase()}.jpg`;
}


// ---------- Render UI ----------
async function renderOrders() {
  const container = document.getElementById("orders-container");
  container.innerHTML = "";

  const orders = await fetchOrders();

  orders.forEach(order => {
    const card = document.createElement("div");
    card.className = "card";

    card.innerHTML = `
      <div class="image-box">
        <img src="${getImage(order.item)}"
             onerror="this.src='images/default.jpg'" />
      </div>

      <div class="card-content">
        <h3>${order.item}</h3>
        <p>${order.order_id}</p>
        <p>Rs ${order.amount}</p>
        <button onclick="openHelp('${order.order_id}')">Need Help</button>
      </div>
    `;

    container.appendChild(card);
  });
}

renderOrders();


// ---------- Modal ----------
function openHelp(order_id) {
  selectedOrder = order_id;
  document.getElementById("modal").classList.remove("hidden");
}

function closeModal() {
  document.getElementById("modal").classList.add("hidden");
}


// ---------- Chat ----------
function startChat() {
  alert(`Starting chat for ${selectedOrder}`);

  // Todo: after finding chat option, otherwise empty:::::: Will get back
}


// ---------- Call ----------
async function startCall() {
  if (!selectedOrder) {
    alert("Please select an order first");
    return;
  }

  const res = await fetch(`${BACKEND_URL}/start-call`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      order_id: selectedOrder
    })
  });

  const data = await res.json();

  console.log("Call triggered:", data);
  alert("Call initiated!");
}

// // ---------- Floating Button ----------
// document.getElementById("help-btn").onclick = () => {
//   openHelp(null);
// };