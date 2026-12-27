
const API = "https://twiggy-genie-api-qncb.onrender.com/api";
const USER_ID = "U003";

const app = document.getElementById("root");

app.innerHTML = `
  <div class="app">
    <nav class="navbar">
      <h2>🍽️ Twiggy Genie</h2>
      <button id="cartButton">🛒 Cart (<span id="cartCount">0</span>)</button>
    </nav>

    <section class="hero">
      <h1>Hungry? Let Twiggy decide!</h1>
      <p>Discover restaurants and order your favourite food.</p>
    </section>

    <section class="restaurants-section">
      <h2>Explore Restaurants</h2>
      <div class="filters">
        <input id="searchInput" placeholder="Search restaurant or cuisine..." />
        <select id="cityFilter">
          <option value="">All Cities</option>
        </select>
      </div>
      <div id="restaurantList">Loading restaurants...</div>
    </section>

    <section class="restaurants-section" id="menuSection" hidden>
      <h2 id="menuTitle">Restaurant Menu</h2>
      <div id="menuList"></div>
    </section>

    <section class="restaurants-section" id="cartSection" hidden>
      <h2>Your Cart</h2>
      <div id="cartItems"></div>
      <h3 id="cartTotal"></h3>
      <button id="clearCartButton">Clear Cart</button>
    </section>

    <p id="message"></p>
  </div>
`;

const restaurantList = document.getElementById("restaurantList");
const searchInput = document.getElementById("searchInput");
const cityFilter = document.getElementById("cityFilter");
const menuSection = document.getElementById("menuSection");
const menuList = document.getElementById("menuList");
const cartSection = document.getElementById("cartSection");
const message = document.getElementById("message");

let allRestaurants = [];

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers
    }
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || data.message || "API request failed");
  }

  return data;
}

function showMessage(text) {
  message.textContent = text;
}

async function loadRestaurants() {
  try {
    allRestaurants = await apiRequest("/restaurants/");

    const cities = [...new Set(allRestaurants.map(r => r.city))].sort();

    cities.forEach(city => {
      const option = document.createElement("option");
      option.value = city;
      option.textContent = city;
      cityFilter.appendChild(option);
    });

    renderRestaurants();
  } catch (error) {
    restaurantList.textContent = "Unable to load restaurants: " + error.message;
  }
}

function renderRestaurants() {
  restaurantList.innerHTML = "";

  const search = searchInput.value.toLowerCase();
  const city = cityFilter.value;

  const filtered = allRestaurants.filter(restaurant => {
    const matchesSearch =
      restaurant.name.toLowerCase().includes(search) ||
      restaurant.cuisine.toLowerCase().includes(search);

    const matchesCity = !city || restaurant.city === city;

    return matchesSearch && matchesCity;
  });

  if (!filtered.length) {
    restaurantList.textContent = "No restaurants found.";
    return;
  }

  filtered.forEach(restaurant => {
    const card = document.createElement("div");
    card.className = "feature";

    const name = document.createElement("h3");
    name.textContent = restaurant.name;

    const cuisine = document.createElement("p");
    cuisine.textContent = restaurant.cuisine;

    const location = document.createElement("p");
    location.textContent = `📍 ${restaurant.city}`;

    const rating = document.createElement("p");
    rating.textContent = `⭐ ${restaurant.rating}`;

    const status = document.createElement("p");
    status.textContent = restaurant.is_open ? "Open" : "Closed";

    const button = document.createElement("button");
    button.textContent = restaurant.is_open ? "View Menu" : "Currently Closed";
    button.disabled = !restaurant.is_open;
    button.addEventListener("click", () => loadMenu(restaurant));

    card.append(name, cuisine, location, rating, status, button);
    restaurantList.appendChild(card);
  });
}

async function loadMenu(restaurant) {
  menuSection.hidden = false;
  cartSection.hidden = true;
  document.getElementById("menuTitle").textContent =
    `${restaurant.name} - Menu`;

  menuList.textContent = "Loading menu...";

  try {
    const dishes = await apiRequest(
      `/restaurants/${encodeURIComponent(restaurant.id)}/menu`
    );

    menuList.innerHTML = "";

    dishes.forEach(dish => {
      const card = document.createElement("div");
      card.className = "feature";

      const name = document.createElement("h3");
      name.textContent = dish.name;

      const details = document.createElement("p");
      details.textContent =
        `${dish.veg_type} | ₹${dish.price} | ⭐ ${dish.rating}`;

      const spice = document.createElement("p");
      spice.textContent = `Spice level: ${dish.spice_level}`;

      const button = document.createElement("button");
      button.textContent = "Add to Cart";
      button.addEventListener("click", () => addToCart(dish));

      card.append(name, details, spice, button);
      menuList.appendChild(card);
    });

    menuSection.scrollIntoView({ behavior: "smooth" });
  } catch (error) {
    menuList.textContent = "Unable to load menu: " + error.message;
  }
}

async function addToCart(dish) {
  try {
    await apiRequest("/cart/add", {
      method: "POST",
      body: JSON.stringify({
        user_id: USER_ID,
        dish_id: dish.id,
        quantity: 1
      })
    });

    showMessage(`${dish.name} added to cart!`);
    await loadCart();
  } catch (error) {
    showMessage("Could not add item: " + error.message);
  }
}

async function loadCart() {
  try {
    const cart = await apiRequest(
      `/cart/?user_id=${encodeURIComponent(USER_ID)}`
    );

    const items = cart.items || [];
    document.getElementById("cartCount").textContent =
      items.reduce((sum, item) => sum + item.quantity, 0);

    const cartItems = document.getElementById("cartItems");
    cartItems.innerHTML = "";

    if (!items.length) {
      cartItems.textContent = "Your cart is empty.";
    }

    items.forEach(item => {
      const row = document.createElement("p");
      row.textContent =
        `${item.name} × ${item.quantity} — ₹${item.subtotal}`;
      cartItems.appendChild(row);
    });

    document.getElementById("cartTotal").textContent =
      `Total: ₹${cart.total_amount || 0}`;

  } catch (error) {
    showMessage("Cart error: " + error.message);
  }
}

searchInput.addEventListener("input", renderRestaurants);
cityFilter.addEventListener("change", renderRestaurants);

document.getElementById("cartButton").addEventListener("click", async () => {
  cartSection.hidden = false;
  menuSection.hidden = true;
  await loadCart();
  cartSection.scrollIntoView({ behavior: "smooth" });
});

document.getElementById("clearCartButton").addEventListener("click", async () => {
  try {
    await apiRequest(`/cart/clear?user_id=${encodeURIComponent(USER_ID)}`, {
      method: "DELETE"
    });
    showMessage("Cart cleared.");
    await loadCart();
  } catch (error) {
    showMessage("Unable to clear cart: " + error.message);
  }
});

loadRestaurants();
loadCart();
