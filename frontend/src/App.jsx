
import { useState } from "react";
import "./App.css";

const API_URL = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

function App() {
  const [profile, setProfile] = useState({
    diet: "veg",
    city: "Bengaluru",
    budget: 500,
    allergens: [],
  });

  const [token, setToken] = useState("");
  const [message, setMessage] = useState("");

  const [cart, setCart] = useState({
    items: [],
    total_amount: 0,
  });

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hi! I'm Twiggy Genie. 🌿 Tell me what you'd like to eat, and I'll help you discover restaurants, explore menus and order food.",
    },
  ]);

  const [loading, setLoading] = useState(false);
  const [registered, setRegistered] = useState(false);

  // REFRESH BACKEND CART

  async function refreshCart(userToken = token) {
    if (!userToken) return;

    try {
      const response = await fetch(`${API_URL}/api/cart`, {
        headers: {
          Authorization: `Bearer ${userToken}`,
        },
      });

      if (!response.ok) {
        throw new Error("Could not refresh cart.");
      }

      const data = await response.json();

      setCart({
        items: data.items || [],
        total_amount: Number(data.total_amount || 0),
      });
    } catch (error) {
      console.error("Cart refresh error:", error);
    }
  }

  // CREATE USER PROFILE

  async function createProfile() {
    if (loading) return;

    try {
      setLoading(true);

      const response = await fetch(`${API_URL}/api/eval/token`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(profile),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not create your profile.");
      }

      setToken(data.token);
      setRegistered(true);

      await refreshCart(data.token);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: `Your profile is ready! You're ordering in ${profile.city} with a ${profile.diet} preference and a ₹${profile.budget} budget. What would you like to eat?`,
        },
      ]);
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  }

  // SEND MESSAGE TO AI

  async function sendMessage(eventOrText) {
    if (eventOrText?.preventDefault) {
      eventOrText.preventDefault();
    }

    const userMessage =
      typeof eventOrText === "string"
        ? eventOrText.trim()
        : message.trim();

    if (!userMessage || loading) return;

    if (!registered || !token) {
      alert("Please create your food profile first.");
      return;
    }

    setMessage("");

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        text: userMessage,
      },
    ]);

    try {
      setLoading(true);

      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          user_token: token,
          message: userMessage,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
      }

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text:
            data.response ||
            data.answer ||
            "I couldn't generate a response.",
        },
      ]);

      await refreshCart(token);
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: `Connection error: ${error.message}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  // START NEW CONVERSATION

  function startNewChat() {
    setMessages([
      {
        role: "assistant",
        text: "Hello again! What are you craving today?",
      },
    ]);

    setMessage("");
  }

  // CART ITEM COUNT

  const itemCount = cart.items.reduce(
    (total, item) => total + Number(item.quantity || 0),
    0
  );

  // FRONTEND

  return (
    <div className="app">

      {/* SIDEBAR */}

      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">🌿</div>

          <div>
            <h2>Twiggy Genie</h2>
            <span>Your AI food companion</span>
          </div>
        </div>

        <button className="new-chat" onClick={startNewChat}>
          + New conversation
        </button>

        <div className="sidebar-section">

          <p className="section-label">
            YOUR FOOD PROFILE
          </p>

          <label>City</label>

          <select
            value={profile.city}
            onChange={(e) =>
              setProfile({
                ...profile,
                city: e.target.value,
              })
            }
            disabled={registered}
          >
            {[
              "Bengaluru",
              "Mumbai",
              "Delhi",
              "Hyderabad",
              "Chennai",
              "Pune",
            ].map((city) => (
              <option key={city} value={city}>
                {city}
              </option>
            ))}
          </select>

          <label>Diet preference</label>

          <select
            value={profile.diet}
            onChange={(e) =>
              setProfile({
                ...profile,
                diet: e.target.value,
              })
            }
            disabled={registered}
          >
            <option value="veg">Vegetarian</option>
            <option value="jain">Jain</option>
            <option value="eggetarian">Eggetarian</option>
            <option value="nonveg">Non-vegetarian</option>
          </select>

          <label>Budget per order (₹)</label>

          <input
            type="number"
            min="1"
            value={profile.budget}
            onChange={(e) =>
              setProfile({
                ...profile,
                budget: Number(e.target.value),
              })
            }
            disabled={registered}
          />

          {!registered ? (
            <button
              className="profile-button"
              onClick={createProfile}
              disabled={loading}
            >
              {loading ? "Creating..." : "Create my profile"}
            </button>
          ) : (
            <div className="profile-success">
              ✓ Profile connected
            </div>
          )}

        </div>

        <div className="sidebar-bottom">
          <span className="online-dot"></span>
          AI assistant ready
        </div>

      </aside>

      {/* MAIN CHAT AREA */}

      <main className="main-content">

        <header className="topbar">

          <div>
            <h3>Food assistant</h3>
            <p>Discover. Choose. Order.</p>
          </div>

          <div className="status-pill">
            <span className="online-dot"></span>
            {registered ? "Profile active" : "Setup required"}
          </div>

        </header>

        <section className="chat-area">

          <div className="welcome">
            <div className="welcome-icon">🍲</div>

            <h1>What are you craving today?</h1>

            <p>
              Tell me what you love. I'll find the food you'll enjoy.
            </p>
          </div>

          {/* CHAT MESSAGES */}

          <div className="messages">

            {messages.map((item, index) => (
              <div
                className={`message ${item.role}`}
                key={index}
              >

                <div className="message-avatar">
                  {item.role === "assistant" ? "🌿" : "🙂"}
                </div>

                <div className="message-bubble">
                  {item.text}
                </div>

              </div>
            ))}

            {loading && (
              <div className="typing">
                Twiggy Genie is thinking...
              </div>
            )}

          </div>

          {/* CHAT INPUT */}

          <div className="chat-bottom">

            <div className="suggestions">

              {[
                "Find vegetarian restaurants",
                "Show me South Indian food",
                "Suggest dishes under ₹300",
              ].map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => sendMessage(suggestion)}
                  disabled={!registered || loading}
                >
                  {suggestion}
                </button>
              ))}

            </div>

            <form className="chat-input" onSubmit={sendMessage}>

              <input
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Ask Twiggy Genie anything about food..."
                disabled={!registered || loading}
                style={{
                  color: "#1f2937",
                  backgroundColor: "#ffffff",
                  caretColor: "#16a34a",
                  opacity: 1,
                }}
              />

              <button
                type="submit"
                disabled={!registered || loading || !message.trim()}
              >
                ➤
              </button>

            </form>

            <p className="disclaimer">
              Twiggy Genie checks your food preferences before ordering.
              Orders require your confirmation.
            </p>

          </div>

        </section>

      </main>

      {/* CART PANEL */}

      <aside className="cart-panel">

        <div className="cart-heading">

          <h3>🛒 Your cart</h3>

          <span>{itemCount} items</span>

        </div>

        {cart.items.length === 0 ? (

          <div className="empty-cart">

            <div>🥡</div>

            <h4>Your cart is empty</h4>

            <p>
              Discover delicious food and add your favourites here.
            </p>

          </div>

        ) : (

          <div className="cart-items">

            {cart.items.map((item, index) => (

              <div
                className="cart-item"
                key={item.dish_id || index}
              >

                <div>

                  <h4>{item.dish_name}</h4>

                  <p>
                    Quantity: {item.quantity}
                  </p>

                  <span>
                    ₹{Number(item.unit_price).toFixed(2)} each
                  </span>

                </div>

                <strong>
                  ₹{Number(item.subtotal).toFixed(2)}
                </strong>

              </div>

            ))}

          </div>

        )}

        {/* CART FOOTER */}

        <div className="cart-footer">

          <div className="total-row">

            <span>Total</span>

            <strong>
              ₹{Number(cart.total_amount).toFixed(2)}
            </strong>

          </div>

          <button
            disabled={
              cart.items.length === 0 ||
              !registered ||
              loading
            }
            className="checkout-button"
            onClick={() => sendMessage("Preview my order")}
          >
            {loading ? "Please wait..." : "Preview my order"}
          </button>

          <p>
            You'll review your order before placing it.
          </p>

        </div>

      </aside>

    </div>
  );
}

export default App;
