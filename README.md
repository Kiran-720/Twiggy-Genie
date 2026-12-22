# Twiggy Genie 🍃

**Order food from any AI assistant, over MCP.**

Twiggy Genie is an AI-powered food ordering platform that allows users to discover restaurants, explore menus, manage carts, and place confirmed orders through natural-language conversations. Powered by Google Gemini and the Model Context Protocol (MCP), it makes food-ordering functionality accessible through a web application and MCP-compatible AI assistants.

## Live Application

- **Frontend:** https://twiggy-genie-ochre.vercel.app/
- **Backend:** https://twiggy-genie-gji4.onrender.com
- **MCP Endpoint:** https://twiggy-genie-mcp-oy17.onrender.com/mcp
- **GitHub Repository:** https://github.com/Kiran-720/Twiggy-Genie

## Evaluator Access

The live application supports self-service profile creation. Evaluators do not need predefined demo credentials.

1. Open the [Twiggy Genie Live Application](https://twiggy-genie-ochre.vercel.app/).
2. Create a food profile by selecting your city, dietary preference, and budget.
3. Once your profile is connected, start chatting with the AI food assistant.
4. Ask for restaurants, cuisines, or dishes matching your preferences.
5. Explore available menus and add dishes to your cart.
6. Preview your order and review the items and total.
7. Confirm the order before placing it.

**Note:** Orders require user confirmation. Dietary preferences and allergen safeguards are applied during food discovery and ordering.

## Key Features

- **AI Food Assistant:** Understands natural-language food requests using Google Gemini.
- **Restaurant Discovery:** Search restaurants using city, cuisine, dietary preferences, and other filters.
- **Personalized Preferences:** Supports vegetarian, Jain, eggetarian, and non-vegetarian preferences, along with registered allergen information.
- **Menu Discovery:** Retrieve restaurant menus and explore available dishes.
- **Cart Management:** Add dishes, view cart contents, and update quantities.
- **Order Preview:** Review items, quantities, and totals before placing an order.
- **Order Confirmation:** Requires explicit user confirmation before order placement, with additional confirmation for high-value orders.
- **Order Tracking:** Retrieve order status.
- **Order Cancellation:** Cancel eligible orders according to their current status.
- **MCP Integration:** Exposes food discovery and ordering operations through 10 MCP tools.
- **User Isolation:** Authenticated users can access only their own data and orders.
- **Safety Guardrails:** Includes dietary compatibility checks, allergen validation, and prompt-injection handling.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| AI Model | Google Gemini |
| AI Agent | Python, Google GenAI SDK |
| Tool Integration | Model Context Protocol (MCP) |
| Local Database | SQLite, SQLAlchemy |
| Deployed Database | Neon PostgreSQL |
| HTTP Communication | HTTPX |
| Validation | Pydantic |
| Testing | Python test modules |

## Architecture

Twiggy Genie consists of four primary components:

1. **React Frontend:** Collects user preferences and provides the chat interface, messages, and cart.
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
    B --> D[(Database)]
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

### 1. Clone the Repository

```bash
git clone https://github.com/Kiran-720/Twiggy-Genie.git
cd Twiggy-Genie
```

### 2. Create a Python Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
BACKEND_URL=http://127.0.0.1:8000
MCP_URL=http://127.0.0.1:8001/mcp
DATASET_DIR=./data
```

For the frontend, create `frontend/.env` using `frontend/.env.example`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Never commit your actual `.env` files or API keys.

### 5. Configure the Dataset

Obtain the restaurant and dish dataset through the competition-provided materials and place the required JSON files in the configured dataset directory.

```text
data/
├── restaurants.json
└── dishes.json
```

Alternatively, configure `DATASET_DIR` to point to the directory containing the dataset files.

**Note:** The dataset is not included in this repository. Redistribution is subject to competition terms and permissions.

### 6. Initialize the Database

After configuring the dataset:

```bash
python -m backend.import_dataset
```

### 7. Start the Backend

```powershell
uvicorn backend.main:app --reload --port 8000
```

Backend address:

```text
http://127.0.0.1:8000
```

### 8. Start the MCP Server

Open another terminal:

```powershell
python -m mcp_server.server
```

MCP endpoint:

```text
http://127.0.0.1:8001/mcp
```

### 9. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local Vite address, normally:

```text
http://localhost:5173
```

## MCP Tools

Twiggy Genie exposes 10 MCP tools:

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
| GET | `/api/restaurants/{restaurant_id}/menu` | Retrieve a restaurant menu |
| POST | `/api/cart/add` | Add a cart item |
| GET | `/api/cart` | View the cart |
| POST | `/api/orders/preview` | Preview an order |
| POST | `/api/orders/place` | Place an order |
| GET | `/api/orders/{order_id}` | Track an order |
| POST | `/api/orders/{order_id}/cancel` | Cancel an order |

Conversational endpoint:

```text
POST /api/chat
```

## Database Design

The application uses SQLAlchemy ORM.

The local development environment uses SQLite, while the deployed backend uses Neon PostgreSQL.

Main entities:

- **User:** Stores user token, dietary preference, allergens, city, and budget.
- **Restaurant:** Stores restaurant details, cuisine, location, and availability.
- **Dish:** Stores menu items, dietary information, allergens, prices, and preparation time.
- **Cart:** Stores user shopping carts.
- **CartItem:** Stores cart items and quantities.
- **Order:** Stores confirmation, status, amount, and timestamps.
- **OrderItem:** Stores purchased dish details and price snapshots.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the entity relationships and database design.

## Testing and Verification

The project includes automated tests covering:

- MCP authentication and tool schemas.
- User data isolation.
- Dietary and allergen safety.
- Restaurant availability restrictions.
- Cart quantity updates.
- Order preview and confirmation.
- High-value order confirmation.
- Order cancellation and tracking.
- Prompt-injection handling.

### Verified Test Results

- **Focused local automated tests:** Order confirmation, rejection, cancellation, MCP tools, and previously verified safety and authentication scenarios passed.
- **Live MCP verification:** Passed.
- **Live MCP tools:** All 10 tools successfully discovered.
- **Frontend deployment:** Public application accessibility verified.
- **Incognito access:** Live application opened successfully without signing in.
- **Order cancellation:** Successfully verified against the deployed application.

Run individual test modules from the project root:

```bash
python -m tests.test_mcp_safety
python -m tests.test_user_isolation
python -m tests.test_mcp_schemas
python -m tests.test_mcp_cancel_order
```

Build the frontend:

```bash
npm --prefix frontend run build
```

The official competition intent evaluation dataset contains 40 intents. The full M6 evaluation requiring at least 25 intents has not been completed. Some evaluation checks require manual verification against actual backend, menu, cart, and tool results.

### Chat Metrics

The chat API returns request-level metrics:
- MCP tool call count.
- Successful Gemini request count.
- Gemini input, output, and total token usage when available.
- Chat request latency in milliseconds.
- Estimated Gemini API cost in USD, calculated from input/output token usage using configurable standard paid-tier Gemini 3.5 Flash-Lite rates ($0.30 per million input tokens and $2.50 per million output tokens). This is an estimate, not actual billing.

These metrics are maintained in memory for the current chat request.

## AI Usage

Google Gemini is used to interpret natural-language requests and support conversational food discovery and ordering.

The AI agent coordinates available MCP tools instead of directly implementing database operations.

Backend services remain responsible for authentication, dietary checks, allergen validation, cart operations, order validation, and order state changes.

AI-assisted development tools were also used during implementation, debugging, testing, and documentation.

## Security and Guardrails

- Authenticated user operations.
- User data and order isolation.
- Explicit confirmation before order placement.
- Additional confirmation for high-value orders.
- Backend dietary and allergen validation.
- Protection against unsafe recommendations involving registered allergens.
- Restaurant descriptions treated as untrusted external data.
- API keys and local database files excluded from version control.

## Current Limitations

- AI conversations require a valid Gemini API key and available API quota.
- The competition dataset must be obtained separately.
- The latest-order shortcut in the agent is maintained in memory and resets when the agent process restarts. Explicit order IDs can be used instead.
- The official intent evaluation suite requires additional manual verification for checks that cannot be established from response text alone.
- The application is a competition prototype and has not been independently audited for production-scale security or reliability.

## Project Status

The main application workflow has been implemented and deployed.

The public frontend and backend are hosted separately, and the MCP server is publicly accessible.

The 10 MCP tools have been verified through a live MCP connection. Focused local tests and live frontend, backend, chat, and metrics checks have passed. The full M6 25-intent evaluation remains incomplete.

## License

No open-source license has been assigned. All rights are reserved by the project owner.
