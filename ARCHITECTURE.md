# Twiggy Genie — System Architecture

## 1. Overview

Twiggy Genie is an AI-powered food-ordering application that enables users to discover restaurants, explore menus, manage carts, preview orders, place confirmed orders, and track or cancel orders.

The system combines:

- React frontend
- FastAPI backend
- Gemini-powered AI agent
- Model Context Protocol (MCP) server
- SQLAlchemy database layer

The Model Context Protocol exposes food-ordering operations as reusable tools that MCP-compatible AI assistants can discover and invoke.

**Live deployment:**

- Frontend: https://twiggy-genie-ochre.vercel.app/
- Backend: https://twiggy-genie-gji4.onrender.com
- MCP endpoint: https://twiggy-genie-mcp-oy17.onrender.com/mcp
- GitHub: https://github.com/Kiran-720/Twiggy-Genie

## 2. Architecture Diagram

```mermaid
flowchart TD
    U[User] --> F[React Frontend]
    F -->|HTTP REST API| B[FastAPI Backend]
    B --> A[AI Agent]
    A -->|Language understanding| G[Google Gemini]
    A -->|MCP Client| M[MCP Server]
    M -->|HTTP requests| B
    B --> D[(Database)]

    subgraph Frontend Layer
        F
    end

    subgraph AI Layer
        A
        G
    end

    subgraph MCP Layer
        M
    end

    subgraph Backend Layer
        B
        D
    end
```

The frontend communicates with the backend through REST APIs. The backend coordinates conversational requests with the AI agent. The agent uses Gemini for language understanding and invokes MCP tools when application operations are required.

The MCP server communicates with backend APIs to execute food-ordering operations.

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| AI Model | Google Gemini |
| Agent Integration | Google GenAI SDK |
| Tool Integration | Model Context Protocol (MCP) |
| Local Database | SQLite |
| Deployed Database | Neon PostgreSQL |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| HTTP Communication | HTTPX |
| Testing | Python test modules |
| Frontend Hosting | Vercel |
| Backend and MCP Hosting | Render |

## 4. Main Components

### 4.1 React Frontend

**Location:** `frontend/`

Responsibilities:

- Collect user preferences such as city, dietary preference, allergens, and budget.
- Provide a conversational chat interface.
- Display restaurant and dish recommendations.
- Display and manage cart information.
- Allow users to preview orders before confirmation.
- Display order-related responses.

The frontend communicates with the backend using HTTP API requests.

The backend URL is configurable through `VITE_API_URL`.

### 4.2 FastAPI Backend

**Location:** `backend/`

Responsibilities:

- Manage user profiles and authentication tokens.
- Retrieve restaurant and dish information.
- Enforce dietary preferences and ordering restrictions.
- Manage shopping carts and item quantities.
- Generate order previews.
- Process confirmed orders.
- Track order status and handle eligible cancellations.
- Communicate with the database.

The backend is the main application layer and enforces business rules independently of AI-generated responses.

### 4.3 AI Agent

**Location:** `agent/`

Responsibilities:

- Understand natural-language food-ordering requests.
- Identify user intent and relevant constraints.
- Maintain conversational context.
- Select appropriate MCP tools.
- Ask for clarification when required.
- Explain restaurant, menu, cart, and order information.
- Require confirmation before placing orders.
- Handle order cancellation requests.

The agent uses Google Gemini for language understanding and MCP tools to interact with application functionality.

Order placement and cancellation follow application-controlled workflows rather than unrestricted model actions.

### 4.4 MCP Server

**Location:** `mcp_server/`

The MCP server exposes food-ordering functionality through ten tools.

| MCP Tool | Responsibility |
|---|---|
| `search_restaurants` | Search available restaurants |
| `get_menu` | Retrieve restaurant menus |
| `add_to_cart` | Add dishes to a cart |
| `update_cart_item` | Update cart quantities |
| `view_cart` | Retrieve cart contents |
| `preview_order` | Generate an order preview |
| `place_order` | Place a confirmed order |
| `reject_order` | Reject a pending order preview |
| `track_order` | Retrieve order status |
| `cancel_order` | Cancel an eligible order |

The MCP server communicates with the FastAPI backend through HTTP requests.

Its backend URL is configurable using `BACKEND_URL`.

## 5. Order Flow

The following sequence describes a typical food-ordering interaction.

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Agent
    participant Gemini
    participant MCP
    participant DB

    User->>Frontend: Enter food request
    Frontend->>Backend: POST /api/chat
    Backend->>Agent: Process request
    Agent->>Gemini: Understand intent
    Gemini-->>Agent: Language response
    Agent->>MCP: Invoke required tool
    MCP->>Backend: Backend API request
    Backend->>DB: Read or update data
    DB-->>Backend: Return result
    Backend-->>MCP: Tool result
    MCP-->>Agent: Tool response
    Agent-->>Backend: Conversational response
    Backend-->>Frontend: Chat response
    Frontend-->>User: Display result

    User->>Frontend: Confirm order
    Frontend->>Backend: Confirmation request
    Backend->>Agent: Process confirmation
    Agent->>MCP: Invoke place_order
    MCP->>Backend: Place confirmed order
    Backend->>DB: Save order
    DB-->>Backend: Order created
    Backend-->>Frontend: Order result
    Frontend-->>User: Display order status
```

The order workflow separates order preview from actual order placement. An order is not placed simply because a preview is generated.

## 6. Order Confirmation and Safety

Twiggy Genie uses an explicit order-confirmation workflow.

1. The user requests food.
2. The agent identifies the requested dishes and constraints.
3. The backend validates the requested items.
4. The system generates an order preview.
5. The user explicitly confirms the order.
6. The backend processes the confirmed order.

Additional safeguards include:

- Dietary preference checks.
- Allergen restrictions.
- Jain food preference checks.
- Restaurant availability validation.
- Budget and high-value order confirmation handling.
- User-specific access controls for carts and orders.
- Restrictions on cancelling orders that are no longer eligible.
- Protection against untrusted instructions embedded in restaurant or dish descriptions.

The backend remains responsible for enforcing business rules. AI-generated responses do not replace backend validation.

## 7. Database Design

The application uses SQLAlchemy ORM.

- Local development uses SQLite.
- The deployed backend uses Neon PostgreSQL.

### Main Entities

| Entity | Table | Purpose |
|---|---|---|
| User | `users` | Stores user profile and authentication token |
| Restaurant | `restaurants` | Stores restaurant information |
| Dish | `dishes` | Stores menu items and food attributes |
| Cart | `carts` | Stores user shopping carts |
| CartItem | `cart_items` | Stores dishes and quantities in carts |
| Order | `orders` | Stores order and confirmation information |
| OrderItem | `order_items` | Stores items belonging to an order |

### Entity Relationships

```mermaid
erDiagram
    User ||--o{ Cart : owns
    User ||--o{ Order : places
    Restaurant ||--o{ Dish : offers
    Cart ||--o{ CartItem : contains
    Dish ||--o{ CartItem : selected
    Cart ||--o{ Order : referenced_by
    Order ||--o{ OrderItem : contains
```

### Important Relationships

- A user can have multiple carts and orders.
- A restaurant can offer multiple dishes.
- A cart can contain multiple cart items.
- Each cart item references a dish.
- An order belongs to a user and references a cart.
- An order can contain multiple order items.

Order items retain dish names and prices so that order details remain available independently of later menu changes.

## 8. API Design

The backend exposes REST endpoints.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/chat` | Process conversational requests |
| POST | `/api/eval/token` | Create an authenticated user token |
| GET | `/api/restaurants/search` | Search restaurants |
| GET | `/api/restaurants/{restaurant_id}/menu` | Retrieve restaurant menu |
| POST | `/api/cart/add` | Add a cart item |
| GET | `/api/cart` | Retrieve cart information |
| PUT | `/api/cart/items/{dish_id}` | Update a cart item |
| POST | `/api/orders/preview` | Preview an order |
| POST | `/api/orders/place` | Place an order |
| GET | `/api/orders/{order_id}` | Retrieve order information |
| POST | `/api/orders/{order_id}/cancel` | Request order cancellation |
| POST | `/api/orders/reject` | Reject a pending order preview |

## 9. Configuration

Configuration is managed through environment variables.

### Backend and Agent

- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `BACKEND_URL`
- `MCP_URL`
- `DATASET_DIR`
- `DATABASE_URL` for deployed database configuration
- `GEMINI_INPUT_PRICE_PER_MILLION_USD`
- `GEMINI_OUTPUT_PRICE_PER_MILLION_USD`

### Frontend

- `VITE_API_URL`

Actual credentials, API keys, and local configuration files must never be committed to the public repository.

The Gemini pricing variables configure estimated standard paid-tier token rates. The default rates for Gemini 3.5 Flash-Lite are $0.30 per million input tokens and $2.50 per million output tokens. These values are estimates and do not represent actual billing.

## 10. Testing Strategy

The project includes automated tests covering:

- MCP tool schemas and execution.
- Authentication and user isolation.
- Dietary and allergen restrictions.
- Closed restaurant ordering restrictions.
- Cart quantity updates.
- Order preview and confirmation.
- Order rejection and cancellation.
- High-value order confirmation.
- Order status simulation.
- Prompt-injection protection.

### Verified Results

| Verification | Result |
|---|---|
| Focused local automated tests | Order confirmation, rejection, cancellation, MCP tools, and previously verified safety and authentication scenarios passed |
| Live MCP connection | Passed |
| MCP tool discovery | All 10 tools discovered |
| Frontend public accessibility | Verified |
| Live backend and chat API | Verified |
| Live order cancellation | Successfully tested |
| Gemini token usage metrics | Verified |
| Estimated Gemini API cost | Verified |

### Official Intent Evaluation

The official competition dataset contains 40 sample intents. The required M6 evaluation of at least 25 intents has not been completed.

Therefore, full M6 compliance is not claimed. Some evaluation checks also require verification against actual backend, menu, cart, and tool results rather than response text alone.

## 11. Engineering Decisions and Trade-offs

### MCP-Based Integration

MCP exposes application capabilities as reusable tools. This separates food-ordering operations from the AI model and allows compatible AI assistants to access application functionality.

### Backend-Controlled Validation

Business rules are enforced by the backend rather than relying only on AI-generated decisions. This reduces the risk of invalid orders and unauthorized operations.

### Database Choice

SQLite provides a lightweight database for local development. Neon PostgreSQL provides managed relational database hosting for the deployed backend.

### In-Memory Conversational State

Some agent-level convenience state, including the latest-order shortcut, is maintained in memory. It may not survive an agent restart. Explicit order IDs are the reliable alternative.

### External AI Dependency

Google Gemini provides natural-language understanding and conversational capabilities. This introduces an external API dependency, including possible quota limits and temporary service availability issues.

### Distributed Deployment

The frontend, backend, and MCP server are deployed as separate services. This allows each component to be maintained and deployed independently, but requires correct service URLs and cross-origin configuration.

## 12. Current Limitations

- The official M6 evaluation of at least 25 intents remains incomplete.
- AI conversations require a valid Gemini API key and available API quota.
- The competition dataset must be obtained separately.
- The latest-order shortcut in the agent is maintained in memory and resets when the agent process restarts. Explicit order IDs are the reliable alternative.
- Gemini cost metrics are estimates based on configured standard paid-tier token rates and may differ from actual billing.
- The project is a competition prototype and has not undergone an independent production security audit.

## 13. Conclusion

Twiggy Genie demonstrates how natural-language AI interaction and MCP-based tool integration can be combined to build a food-ordering application.

Its architecture separates conversational intelligence from application business logic. Gemini handles language understanding, MCP provides reusable tool interfaces, and the FastAPI backend enforces authentication, validation, and order-processing rules.

The deployed application provides a working frontend, backend, and MCP server with ten discoverable food-ordering tools.
