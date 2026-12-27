const API = "https://twiggy-genie-api-qncb.onrender.com/api";
let USER_ID = "U003";

const app = document.getElementById("root");

app.innerHTML = `
  <div class="app">
    <nav class="navbar">
      <a class="brand" href="#">
        <span class="brand-icon">✳</span>
        <span>Twiggy<span class="brand-accent">Genie</span></span>
      </a>
      <div class="nav-right">
        <span class="nav-caption">Your personal food assistant</span>
        <button class="cart-button" id="cartButton">
          <span>🛒</span> My Cart <b id="cartCount">0</b>
        </button>
      </div>
    </nav>

    <section class="hero">
      <div class="hero-copy">
        <span class="eyebrow"><span class="pulse"></span> YOUR AI-POWERED FOOD COMPANION</span>
        <h1>Good food.<br><em>Good mood.</em></h1>
        <p class="hero-description">
          Discover delicious meals, explore local favourites and let Twiggy
          help you find exactly what you're craving.
        </p>
        <button class="primary-button" id="exploreButton">
          Explore restaurants <span>↗</span>
        </button>
        <div class="hero-note">
          <span>✦</span> Fresh picks. Smart choices. Happy bites.
        </div>
      </div>
      <div class="hero-visual">
        <img
          class="hero-image"
          src="https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=1100&q=85"
          alt="Fresh colourful food bowl"
        />
        <div class="floating-card">
          <span class="floating-icon">✦</span>
          <div><strong>Made for your cravings</strong><small>Discover your next favourite</small></div>
        </div>
        <div class="hero-sticker">EAT<br>HAPPY!</div>
      </div>
    </section>

    <section class="quick-stats">
      <div><strong>01</strong><span>Discover local gems</span></div>
      <div><strong>02</strong><span>Explore tasty menus</span></div>
      <div><strong>03</strong><span>Order with ease</span></div>
    </section>

    <section class="restaurants-section" id="restaurantsSection">
      <div class="section-heading">
        <div>
          <span class="eyebrow">A LITTLE SOMETHING DELICIOUS</span>
          <h2>Find your <em>next bite.</em></h2>
          <p>Good things are cooking near you.</p>
        </div>
        <span class="section-sparkle">✳</span>
      </div>

      <div class="filters">
        <label class="search-box">
          <span>⌕</span>
          <input id="searchInput" type="search" placeholder="Search restaurants or cuisines..." />
        </label>
        <select id="cityFilter" aria-label="Filter by city">
          <option value="">All cities</option>
        </select>
      </div>

      <div class="results-line">
        <span id="resultCount">Finding delicious places...</span>
        <span class="open-label"><i></i> Open restaurants</span>
      </div>
      <div id="restaurantList" class="restaurant-grid">
        <div class="loading-card">Finding delicious places for you...</div>
      </div>
    </section>

    <section class="menu-section" id="menuSection" hidden>
      <div class="section-heading compact-heading">
        <div>
          <span class="eyebrow">FRESH FROM THE KITCHEN</span>
          <h2 id="menuTitle">Explore the <em>menu.</em></h2>
        </div>
        <button class="text-button" id="backToRestaurants">← All restaurants</button>
      </div>
      <div id="menuList" class="menu-grid"></div>
    </section>

    <section class="cart-section" id="cartSection" hidden>
      <div class="section-heading compact-heading">
        <div>
          <span class="eyebrow">THE GOOD STUFF</span>
          <h2>Your <em>cart.</em></h2>
        </div>
        <button class="text-button" id="backToMenu">← Continue exploring</button>
      </div>
      <div class="cart-panel">
        <div id="cartItems" class="cart-items"></div>
        <div class="cart-summary">
          <span>Order total</span>
          <strong id="cartTotal">₹0</strong>
          <button class="primary-button clear-cart-button" id="clearCartButton">Clear cart</button>
        </div>
      </div>
    </section>

    <div id="message" class="toast" role="status" aria-live="polite"></div>

    <footer class="footer">
      <a class="brand footer-brand" href="#"><span class="brand-icon">✳</span> Twiggy<span class="brand-accent">Genie</span></a>
      <p>Made with a little magic and a lot of love for food.</p>
      <span>© 2026 Twiggy Genie</span>
    </footer>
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
let toastTimer;

const foodImages = [
  "photo-1512621776951-a57141f2eefd",
  "photo-1568901346375-23c9450c58cd",
  "photo-1565299624946-b28f40a0ae38",
  "photo-1546069901-ba9599a7e63c",
  "photo-1565958011703-44f9829ba187",
  "photo-1540189549336-e6e99c3679fe",
  "photo-1555939594-58d7cb561ad1",
  "photo-1473093295043-cdd812d0e601"
];

function imageUrl(id, width = 650) {
  return `https://images.unsplash.com/${id}?auto=format&fit=crop&w=${width}&q=82`;
}

function dishImage(dish) {
  const name = String(dish.name || dish.dish_name || "").toLowerCase();

  if (name.includes("dosa")) 
    return imageUrl("photo-1668236543090-82eba5ee5976", 500);

  if (name.includes("fried rice") || name.includes("rice"))
    return imageUrl("photo-1603133872878-684f208fb84b", 500);

  if (name.includes("burger"))
    return imageUrl("photo-1568901346375-23c9450c58cd", 500);

  if (name.includes("salad"))
    return imageUrl("photo-1512621776951-a57141f2eefd", 500);

  if (name.includes("pizza"))
    return imageUrl("photo-1565299624946-b28f40a0ae38", 500);

  if (name.includes("biryani"))
    return imageUrl("photo-1563379091339-03246963d51a", 500);

  return "";
}

function restaurantImage(restaurant, index) {
  const cuisine = String(restaurant.cuisine || "").toLowerCase();
  if (cuisine.includes("pizza")) return imageUrl("photo-1565299624946-b28f40a0ae38");
  if (cuisine.includes("burger")) return imageUrl("photo-1568901346375-23c9450c58cd");
  if (cuisine.includes("indian") || cuisine.includes("north") || cuisine.includes("south"))
    return imageUrl("photo-1546833999-b9f581a1996d");
  if (cuisine.includes("healthy") || cuisine.includes("salad"))
    return imageUrl("photo-1512621776951-a57141f2eefd");
  return imageUrl(foodImages[index % foodImages.length]);
}

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers
    }
  });

  let data;
  try {
    data = await response.json();
  } catch {
    data = {};
  }

  if (!response.ok) {
    throw new Error(data.detail || data.message || "API request failed");
  }
  return data;
}

function showMessage(text) {
  message.textContent = text;
  message.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => message.classList.remove("show"), 3200);
}

function showSection(section) {
  menuSection.hidden = section !== "menu";
  cartSection.hidden = section !== "cart";
  document.getElementById("restaurantsSection").hidden = section !== "restaurants";
}

async function loadRestaurants() {
  try {
    allRestaurants = await apiRequest("/restaurants/");
    const cities = [...new Set(allRestaurants.map(r => r.city).filter(Boolean))].sort();

    cities.forEach(city => {
      const option = document.createElement("option");
      option.value = city;
      option.textContent = city;
      cityFilter.appendChild(option);
    });

    renderRestaurants();
  } catch (error) {
    restaurantList.innerHTML = "";
    const errorBox = document.createElement("div");
    errorBox.className = "empty-state";
    errorBox.textContent = "Unable to load restaurants: " + error.message;
    restaurantList.appendChild(errorBox);
  }
}

function renderRestaurants() {
  restaurantList.innerHTML = "";
  const search = searchInput.value.trim().toLowerCase();
  const city = cityFilter.value;

  const filtered = allRestaurants.filter(restaurant => {
    const matchesSearch =
      String(restaurant.name || "").toLowerCase().includes(search) ||
      String(restaurant.cuisine || "").toLowerCase().includes(search);
    const matchesCity = !city || restaurant.city === city;
    return matchesSearch && matchesCity;
  });

  document.getElementById("resultCount").textContent =
    `${filtered.length} ${filtered.length === 1 ? "place" : "places"} to explore`;

  if (!filtered.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "No restaurants found. Try another search.";
    restaurantList.appendChild(empty);
    return;
  }

  filtered.forEach(restaurant => {
    const index = allRestaurants.indexOf(restaurant);
    const card = document.createElement("article");
    card.className = "restaurant-card";

    const imageWrap = document.createElement("div");
    imageWrap.className = "restaurant-image-wrap";

    const img = document.createElement("img");
    img.src = restaurantImage(restaurant, index);
    img.alt = restaurant.name || "Restaurant food";
    img.loading = "lazy";
    img.onerror = () => { img.src = imageUrl(foodImages[index % foodImages.length]); };

    const status = document.createElement("span");
    status.className = restaurant.is_open ? "status-badge" : "status-badge closed";
    status.textContent = restaurant.is_open ? "● Open now" : "Closed";

    imageWrap.append(img, status);

    const content = document.createElement("div");
    content.className = "restaurant-content";

    const cuisine = document.createElement("span");
    cuisine.className = "card-kicker";
    cuisine.textContent = restaurant.cuisine || "Food & Dining";

    const name = document.createElement("h3");
    name.textContent = restaurant.name;

    const meta = document.createElement("div");
    meta.className = "restaurant-meta";

    const location = document.createElement("span");
    location.textContent = `⌖ ${restaurant.city || "Location unavailable"}`;

    const rating = document.createElement("span");
    rating.textContent = `★ ${restaurant.rating ?? "New"}`;

    meta.append(location, rating);

    const button = document.createElement("button");
    button.className = "card-button";
    button.textContent = restaurant.is_open ? "Explore menu ↗" : "Currently closed";
    button.disabled = !restaurant.is_open;
    button.addEventListener("click", () => loadMenu(restaurant));

    content.append(cuisine, name, meta, button);
    card.append(imageWrap, content);
    restaurantList.appendChild(card);
  });
}

async function loadMenu(restaurant) {
  showSection("menu");
  document.getElementById("menuTitle").textContent = `${restaurant.name} menu`;
  menuList.innerHTML = '<div class="loading-card">Preparing the menu...</div>';

  try {
    const dishes = await apiRequest(
      `/restaurants/${encodeURIComponent(restaurant.id)}/menu`
    );

    menuList.innerHTML = "";
    if (!dishes.length) {
      menuList.textContent = "No dishes are available right now.";
      return;
    }

    dishes.forEach((dish, index) => {
      const card = document.createElement("article");
      card.className = "menu-card";

      const image = document.createElement("img");
      image.src = dishImage(dish);
      image.onerror = () => { image.style.display = "none"; };
      image.alt = dish.name || "Food dish";
      image.loading = "lazy";

      const info = document.createElement("div");
      info.className = "menu-card-content";

      const name = document.createElement("h3");
      name.textContent = dish.name;

      const details = document.createElement("p");
      details.className = "dish-details";
      details.textContent = `${dish.veg_type || "Chef's special"} · ★ ${dish.rating ?? "New"}`;

      const spice = document.createElement("p");
      spice.className = "spice-level";
      spice.textContent = `Spice level: ${dish.spice_level ?? "Not specified"}`;

      const bottom = document.createElement("div");
      bottom.className = "dish-bottom";

      const price = document.createElement("strong");
      price.textContent = `₹${dish.price}`;

      const button = document.createElement("button");
      button.className = "add-button";
      button.textContent = "+ Add";
      button.addEventListener("click", () => addToCart(dish));

      bottom.append(price, button);
      info.append(name, details, spice, bottom);
      card.append(image, info);
      menuList.appendChild(card);
    });

    menuSection.scrollIntoView({ behavior: "smooth", block: "start" });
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
    showMessage(`${dish.name} added to your cart!`);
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
      const empty = document.createElement("p");
      empty.className = "empty-cart";
      empty.textContent = "Your cart is waiting for something delicious.";
      cartItems.appendChild(empty);
    }

    items.forEach(item => {
      const row = document.createElement("div");
      row.className = "cart-row";

      const name = document.createElement("strong");
      name.textContent = item.name;

      const quantity = document.createElement("span");
      quantity.textContent = `× ${item.quantity}`;

      const subtotal = document.createElement("b");
      subtotal.textContent = `₹${item.subtotal}`;

      row.append(name, quantity, subtotal);
      cartItems.appendChild(row);
    });

    document.getElementById("cartTotal").textContent =
      `₹${cart.total_amount || 0}`;
  } catch (error) {
    showMessage("Cart error: " + error.message);
  }
}

searchInput.addEventListener("input", renderRestaurants);
cityFilter.addEventListener("change", renderRestaurants);

document.getElementById("exploreButton").addEventListener("click", () => {
  document.getElementById("restaurantsSection").scrollIntoView({ behavior: "smooth" });
});

document.getElementById("cartButton").addEventListener("click", async () => {
  showSection("cart");
  await loadCart();
  cartSection.scrollIntoView({ behavior: "smooth", block: "start" });
});

document.getElementById("backToRestaurants").addEventListener("click", () => {
  showSection("restaurants");
  document.getElementById("restaurantsSection").scrollIntoView({ behavior: "smooth" });
});

document.getElementById("backToMenu").addEventListener("click", () => {
  showSection("restaurants");
  document.getElementById("restaurantsSection").scrollIntoView({ behavior: "smooth" });
});

document.getElementById("clearCartButton").addEventListener("click", async () => {
  try {
    await apiRequest(`/cart/clear?user_id=${encodeURIComponent(USER_ID)}`, {
      method: "DELETE"
    });
    showMessage("Your cart has been cleared.");
    await loadCart();
  } catch (error) {
    showMessage("Unable to clear cart: " + error.message);
  }
});

loadRestaurants();
loadCart();


/* =====================================
   TWIGGY GENIE - AI ASSISTANT
===================================== */

app.insertAdjacentHTML("beforeend", `
  <button id="aiLauncher" class="ai-launcher">
    <span class="ai-launcher-icon">✦</span>
    <span>Ask Twiggy AI</span>
    <span class="ai-online"></span>
  </button>

  <section id="aiPanel" class="ai-panel">
    <header class="ai-header">
      <div class="ai-avatar">✳</div>
      <div class="ai-heading">
        <strong>Twiggy Genie AI</strong>
        <span><i></i> Your personal food assistant</span>
      </div>
      <button id="aiClose" class="ai-close">×</button>
    </header>

    <div class="ai-profile">
      <select id="aiDiet">
        <option value="veg">Vegetarian</option>
        <option value="jain">Jain</option>
        <option value="eggetarian">Eggetarian</option>
        <option value="nonveg">Non-Veg</option>
      </select>
      <input id="aiCity" placeholder="Your city" />
      <input id="aiBudget" type="number" value="500" min="1" placeholder="Budget ₹" />
      <input id="aiAllergens" placeholder="Allergens (comma separated)" />
    </div>

    <div id="aiMessages" class="ai-messages">
      <div class="ai-welcome">
        <span class="ai-sparkle">✦</span>
        <h3>Hungry? I've got you.</h3>
        <p>Tell me what you're craving. I'll find something delicious.</p>
      </div>

      <div class="ai-quick-prompts">
        <button data-prompt="Suggest the best food for me">✨ Surprise me</button>
        <button data-prompt="Show me vegetarian food">🥗 Veg food</button>
        <button data-prompt="Suggest Jain food">🌿 Jain food</button>
        <button data-prompt="Find food within my budget">💰 Budget meals</button>
      </div>
    </div>

    <form id="aiForm" class="ai-input-area">
      <input id="aiInput" placeholder="Ask me anything about food..." autocomplete="off" required />
      <button id="aiSend" type="submit">➤</button>
    </form>
    <div class="ai-footnote">Powered by Twiggy Genie AI · MCP</div>
  </section>
`);

const aiPanel = document.getElementById("aiPanel");
const aiMessages = document.getElementById("aiMessages");
const aiInput = document.getElementById("aiInput");

let aiToken = null;
let aiBusy = false;

document.getElementById("aiLauncher").onclick = () => {
  aiPanel.classList.add("ai-open");
};

document.getElementById("aiClose").onclick = () => {
  aiPanel.classList.remove("ai-open");
};

function aiBubble(text, type = "bot") {
  const bubble = document.createElement("div");
  bubble.className = `ai-bubble ${type}`;
  bubble.textContent = text;
  aiMessages.appendChild(bubble);
  aiMessages.scrollTop = aiMessages.scrollHeight;
  return bubble;
}

function decodeAiToken(token) {
  const payload = token.split(".")[1];
  const base64 = payload.replace(/-/g, "+").replace(/_/g, "/");
  const decoded = atob(base64);
  const bytes = Uint8Array.from(decoded, c => c.charCodeAt(0));
  return JSON.parse(new TextDecoder().decode(bytes));
}

async function getAiToken() {
  if (aiToken) return aiToken;

  const cityInput = document.getElementById("aiCity");
  const city = cityInput.value.trim() ||
    (allRestaurants[0] && allRestaurants[0].city) || "";

  if (!city) {
    throw new Error("Please enter your city first.");
  }

  const profile = {
    diet: document.getElementById("aiDiet").value,
    allergens: document.getElementById("aiAllergens").value
      .split(",").map(x => x.trim().toLowerCase()).filter(Boolean),
    city,
    budget: Number(document.getElementById("aiBudget").value) || 500
  };

  const result = await apiRequest("/eval/token", {
    method: "POST",
    body: JSON.stringify(profile)
  });

  aiToken = result.token;
  const claims = decodeAiToken(aiToken);

  // Keep AI and cart on the same authenticated user.
  USER_ID = claims.sub;

  await loadCart();

  return aiToken;
}

function showAiRecommendations(items) {
  if (!Array.isArray(items) || !items.length) return;

  const heading = document.createElement("div");
  heading.className = "ai-results-heading";
  heading.textContent = "Picked for you ?";
  aiMessages.appendChild(heading);

  items.slice(0, 5).forEach(item => {
    const dish = item.dish || item;
    const restaurant = item.restaurant || {};

    const card = document.createElement("div");
    card.className = "ai-food-card";

    const info = document.createElement("div");
    info.className = "ai-food-info";

    const name = document.createElement("strong");
    name.textContent = dish.name || dish.dish_name || dish.title || "Recommended dish";

    const details = document.createElement("span");
    const price = dish.price ?? dish.displayed_price;
    details.textContent =
      `${price != null ? "?" + price : ""}` +
      `${dish.veg_type ? " ? " + dish.veg_type : ""}` +
      `${dish.rating ? " ? ? " + dish.rating : ""}` +
      `${restaurant.name ? " ? " + restaurant.name : ""}`;

    info.append(name, details);

    const add = document.createElement("button");
    add.className = "ai-add-button";
    add.textContent = "+ Add";

    add.onclick = async () => {
      const dishId = dish.id || dish.dish_id;

      if (!dishId) {
        aiBubble("Dish ID is missing. Please try another recommendation.", "bot");
        return;
      }

      add.disabled = true;
      add.textContent = "Adding...";

      try {
        await apiRequest("/cart/add", {
          method: "POST",
          body: JSON.stringify({
            user_id: USER_ID,
            dish_id: dishId,
            quantity: 1
          })
        });

        add.textContent = "Added ?";
        await loadCart();
        aiBubble(`${name.textContent} added to your cart!`, "bot");
      } catch (error) {
        add.disabled = false;
        add.textContent = "+ Add";
        aiBubble("Couldn't add this dish: " + error.message, "bot");
      }
    };

    card.append(info, add);
    aiMessages.appendChild(card);
  });

  aiMessages.scrollTop = aiMessages.scrollHeight;
}
async function sendAiMessage(messageText) {
  if (!messageText.trim() || aiBusy) return;

  aiBusy = true;
  aiInput.disabled = true;
  document.getElementById("aiSend").disabled = true;

  aiBubble(messageText, "user");

  const typing = aiBubble("Twiggy is thinking...", "typing");

  try {
    const token = await getAiToken();

    const response = await fetch(`${API}/agent/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      },
      body: JSON.stringify({ message: messageText })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "AI request failed.");
    }

    typing.remove();

    aiBubble(
      data.message || data.response || "Here is what I found for you!",
      "bot"
    );

    showAiRecommendations(data.recommendations || []);

    if (data.order) {
      const order = document.createElement("div");
      order.className = "ai-order-card";
      order.textContent =
        "✓ Order update: " +
        (data.order.message || data.order.status || "Order processed");
      aiMessages.appendChild(order);
    }

    await loadCart();

  } catch (error) {
    typing.remove();
    aiBubble("Sorry! " + error.message, "bot");
  } finally {
    aiBusy = false;
    aiInput.disabled = false;
    document.getElementById("aiSend").disabled = false;
    aiInput.focus();
  }
}

document.getElementById("aiForm").addEventListener("submit", event => {
  event.preventDefault();
  const value = aiInput.value.trim();
  if (!value) return;

  aiInput.value = "";
  sendAiMessage(value);
});

document.querySelectorAll(".ai-quick-prompts button").forEach(button => {
  button.addEventListener("click", () => {
    sendAiMessage(button.dataset.prompt);
  });
});

