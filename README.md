# Twiggy Genie 🍃

**Order food from any AI assistant, over MCP.**

Twiggy Genie is an AI-powered food ordering platform that enables users to discover restaurants, explore menus, manage carts, and place confirmed orders through natural-language conversations. It uses Google Gemini and the Model Context Protocol (MCP) to make food-ordering capabilities accessible to MCP-compatible AI assistants.

## Features

- **AI Food Assistant:** Understands natural-language food requests using Google Gemini.
- **Restaurant Discovery:** Search restaurants by city, cuisine, dietary preference, rating, and other filters.
- **Personalized Food Preferences:** Supports vegetarian, Jain, eggetarian, and non-vegetarian preferences, along with allergen information.
- **Menu Discovery:** Retrieves restaurant menus while considering user preferences.
- **Cart Management:** Add dishes, view cart contents, and update item quantities.
- **Order Preview:** Review cart contents and totals before placing an order.
- **Order Confirmation:** Requires explicit confirmation before placing orders, including additional confirmation for high-value orders.
- **Order Tracking:** Retrieve order status.
- **Order Cancellation:** Cancel orders when their current status allows it.
- **MCP Integration:** Exposes food-ordering functionality through 10 MCP tools.
- **User Isolation:** Authenticated users access their own data and orders.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| AI Model | Google Gemini |
| AI Agent | Python, Google GenAI SDK |
| Tool Integration | Model Context Protocol (MCP) |
| Database | SQLite, SQLAlchemy |
| HTTP Communication | HTTPX |
| Validation | Pydantic |
| Testing | Python test modules |

## Architecture

Twiggy Genie consists of four primary components:

1. **React Frontend:** Collects user preferences and displays the chat interface, messages, and cart.
2. **AI Agent:** Interprets natural-language requests and coordinates MCP tool calls.
3. **MCP Server:** Exposes restaurant discovery, menu, cart, and order operations as MCP tools.
4. **FastAPI Backend:** Handles authentication, business rules, database operations, and order processing.

### Architecture Diagram

```mermaid
flowchart TD
    U[User] --> F[React Frontend]
    F --> B[FastAPI Backend]
    B --> A[AI Agent]
    A --> G[Google Gemini]
    A --> M[MCP Server]
    M --> B
    B --> D[(SQLite Database)]
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architecture, database design, order flow, and engineering decisions.

## Project Structure

```text
Twiggy-Genie/
│
├── agent/
│   └── agent.py
│
├── backend/
│   ├── main.py
│   ├── chat_routes.py
│   ├── database.py
│   ├── models.py
│   ├── restaurant_models.py
│   ├── dish_models.py
│   ├── cart_models.py
│   ├── order_models.py
│   └── import_dataset.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── App.css
│   ├── package.json
│   └── .env.example
│
├── mcp_server/
│   └── server.py
│
├── tests/
│   ├── evaluation_results.json
│   └── test_*.py
│
├── data/
│
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── ARCHITECTURE.md
```

## Setup and Installation

### Prerequisites

- Python 3.10 or compatible version
- Node.js and npm
- Google Gemini API key
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Kiran-720/Twiggy-Genie.git
cd Twiggy-Genie
```

### 2. Create a Python virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
BACKEND_URL=http://127.0.0.1:8000
MCP_URL=http://127.0.0.1:8001/mcp
DATASET_DIR=./data
```

Never commit your actual `.env` file or API key.

### 5. Configure the dataset

The application uses the Twiggy Genie restaurant and dish dataset.

Obtain the dataset through the competition-provided materials and place the required JSON files in the configured dataset directory:

```text
data/
├── restaurants.json
└── dishes.json
```

Alternatively, set `DATASET_DIR` in `.env` to the directory containing the dataset files.

**Note:** The dataset is not included in this repository. Dataset redistribution is subject to the competition's terms and permissions.

### 6. Initialize the database

After configuring the dataset, run:

```bash
python -m backend.import_dataset
```

This imports restaurant and dish records into the application's SQLite database.

### 7. Start the backend

Open a terminal at the project root:

```powershell
uvicorn backend.main:app --reload --port 8000
```

Backend address:

```text
http://127.0.0.1:8000
```

### 8. Start the MCP server

Open another terminal at the project root:

```powershell
python -m mcp_server.server
```

MCP endpoint:

```text
http://127.0.0.1:8001/mcp
```

### 9. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local Vite address shown in the terminal, normally:

```text
http://localhost:5173
```

## MCP Tools

Twiggy Genie exposes the following 10 MCP tools:

| Tool | Purpose |
|---|---|
| `search_restaurants` | Search restaurants using filters |
| `get_menu` | Retrieve a restaurant menu |
| `add_to_cart` | Add dishes to the cart |
| `update_cart_item` | Update an existing item's quantity |
| `view_cart` | Retrieve the current cart |
| `preview_order` | Preview an order before placement |
| `place_order` | Place a confirmed order |
| `reject_order` | Reject a pending order preview |
| `track_order` | Retrieve order status |
| `cancel_order` | Cancel an eligible order |

## API Overview

The FastAPI backend provides REST API operations including:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/eval/token` | Create an authenticated user token |
| GET | `/api/restaurants/search` | Search restaurants |
| GET | `/api/restaurants/{restaurant_id}/menu` | Retrieve a menu |
| POST | `/api/cart/add` | Add a cart item |
| GET | `/api/cart` | View the cart |
| POST | `/api/orders/preview` | Preview an order |
| POST | `/api/orders/place` | Place an order |
| GET | `/api/orders/{order_id}` | Track an order |
| POST | `/api/orders/{order_id}/cancel` | Cancel an order |

The conversational endpoint is:

```text
POST /api/chat
```

## Database Design

The application uses SQLite with SQLAlchemy ORM.

Main entities:

- **User:** Stores user token, dietary preference, allergens, city, and budget.
- **Restaurant:** Stores restaurant details, cuisine, location, and availability information.
- **Dish:** Stores menu items, dietary information, allergens, prices, and preparation time.
- **Cart:** Stores user shopping carts.
- **CartItem:** Stores cart items and quantities.
- **Order:** Stores order confirmation, status, amount, and timestamps.
- **OrderItem:** Stores purchased dish details and price snapshots.

See [ARCHITECTURE.md](ARCHITECTURE.md) for entity relationships.

## Testing

The project includes tests covering:

- MCP authentication and tool schemas.
- User data isolation.
- Dietary and allergen safety.
- Restaurant availability restrictions.
- Cart quantity updates.
- Order preview and confirmation.
- High-value order confirmation.
- Order cancellation and tracking.
- Prompt-injection handling.

Run individual test modules from the project root:

```bash
python -m tests.test_mcp_safety
python -m tests.test_user_isolation
python -m tests.test_mcp_schemas
python -m tests.test_mcp_cancel_order
```

A frontend production build has also been verified using:

```bash
npm --prefix frontend run build
```

The official intent evaluation suite contains 40 intents. Complete evaluation and deployment verification remain separate tasks. Some recorded AI evaluation attempts encountered temporary Gemini API availability or quota errors.

## AI Usage

Google Gemini is used to interpret natural-language requests and support conversational food discovery and ordering.

The AI agent coordinates available MCP tools rather than directly implementing database operations. The backend remains responsible for authentication, dietary checks, cart operations, order validation, and order state changes.

AI-assisted development tools were also used during implementation, debugging, and documentation.

## Current Limitations

- A valid Gemini API key and available API quota are required for AI conversations.
- The competition dataset must be obtained separately.
- The current development database uses SQLite.
- The latest-order shortcut in the agent is maintained in memory and resets when the agent process restarts. Explicit order IDs can be used instead.
- Public deployment, production configuration, and complete live-link verification are still pending.

## Security Notes

- User operations use authenticated tokens.
- User data and orders are isolated by authentication.
- Order placement requires confirmation.
- Dietary and allergen compatibility is checked by the backend.
- Restaurant descriptions are treated as untrusted data.
- API keys and local database files must not be committed.

## Project Status

Local backend, MCP server, and frontend development have been implemented.

The frontend production build and several backend and MCP safety, authentication, cart, and order tests have passed.

Deployment, complete competition evaluation, and final submission verification remain outstanding.

## License

No open-source license has been assigned yet. All rights are reserved by the project owner.
