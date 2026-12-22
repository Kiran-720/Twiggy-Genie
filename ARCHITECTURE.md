\# Twiggy Genie — System Architecture



\## 1. Overview



Twiggy Genie is an AI-powered food-ordering application that allows users to discover restaurants, explore menus, manage carts, preview orders, place orders, and track or cancel orders.



The system uses a React frontend, FastAPI backend, an MCP server, and a Gemini-powered AI agent.



The Model Context Protocol (MCP) exposes food-ordering operations as tools that an AI assistant can discover and invoke.



\## 2. Architecture Diagram



```mermaid

flowchart TD

&#x20;   U\[User] --> F\[React Frontend]

&#x20;   F -->|HTTP REST API| B\[FastAPI Backend]

&#x20;   F -->|Chat request| B

&#x20;   B --> A\[AI Agent]

&#x20;   A -->|Gemini API| G\[Google Gemini]

&#x20;   A -->|MCP Client| M\[MCP Server]

&#x20;   M -->|HTTP requests| B

&#x20;   B --> D\[(SQLite Database)]



&#x20;   subgraph Frontend

&#x20;       F

&#x20;   end



&#x20;   subgraph AI Layer

&#x20;       A

&#x20;       G

&#x20;   end



&#x20;   subgraph MCP Layer

&#x20;       M

&#x20;   end



&#x20;   subgraph Backend Layer

&#x20;       B

&#x20;       D

&#x20;   end

```



\## 3. Technology Stack



| Layer | Technology |

|---|---|

| Frontend | React, Vite, JavaScript, CSS |

| Backend | Python, FastAPI |

| AI model | Google Gemini |

| Agent integration | Google GenAI SDK |

| Tool integration | Model Context Protocol (MCP) |

| Database | SQLite |

| ORM | SQLAlchemy |

| Validation | Pydantic |

| HTTP communication | HTTPX |

| Testing | Python test modules |



\## 4. Main Components



\### 4.1 React Frontend



Location: `frontend/`



Responsibilities:



\- Collect user preferences such as city, dietary preference, allergens, and budget.

\- Provide a conversational chat interface.

\- Display restaurant and food-ordering responses.

\- Display and manage cart information.

\- Allow users to preview orders before confirmation.



The frontend communicates with the backend using HTTP API requests.



The backend URL is configurable through `VITE\_API\_URL`.



\### 4.2 FastAPI Backend



Location: `backend/`



Responsibilities:



\- Manage user profiles and authentication tokens.

\- Retrieve restaurant and dish information.

\- Enforce food preferences and ordering restrictions.

\- Manage shopping carts and quantities.

\- Create order previews and process confirmed orders.

\- Track order status and handle cancellation.

\- Communicate with the SQLite database.



The backend is the main application layer and handles business rules independently of the AI model.



\### 4.3 AI Agent



Location: `agent/`



Responsibilities:



\- Understand natural-language food-ordering requests.

\- Identify user intent and relevant constraints.

\- Maintain conversational context.

\- Select appropriate MCP tools.

\- Ask for clarification when required.

\- Explain restaurant, menu, cart, and order information.

\- Require confirmation before placing orders.

\- Handle order cancellation requests.



The agent uses Google Gemini for language understanding and MCP tools to interact with the application.



Order placement and cancellation are handled through application-controlled workflows rather than unrestricted model actions.



\### 4.4 MCP Server



Location: `mcp\_server/`



The MCP server exposes the food-ordering backend through ten tools.



| MCP tool | Responsibility |

|---|---|

| `search\_restaurants` | Search available restaurants |

| `get\_menu` | Retrieve restaurant menus |

| `add\_to\_cart` | Add dishes to a cart |

| `update\_cart\_item` | Update cart quantities |

| `view\_cart` | Retrieve cart contents |

| `preview\_order` | Generate an order preview |

| `place\_order` | Place a confirmed order |

| `reject\_order` | Reject a pending order |

| `track\_order` | Retrieve order status |

| `cancel\_order` | Cancel an eligible order |



The MCP server communicates with the FastAPI backend through HTTP requests. Its backend URL is configurable using `BACKEND\_URL`.



\## 5. Order Flow



```mermaid

sequenceDiagram

&#x20;   participant User

&#x20;   participant Frontend

&#x20;   participant Agent

&#x20;   participant Gemini

&#x20;   participant MCP

&#x20;   participant Backend

&#x20;   participant DB



&#x20;   User->>Frontend: Enter food request

&#x20;   Frontend->>Backend: POST /api/chat

&#x20;   Backend->>Agent: Process request

&#x20;   Agent->>Gemini: Understand intent

&#x20;   Gemini-->>Agent: Intent and response

&#x20;   Agent->>MCP: Invoke required tool

&#x20;   MCP->>Backend: Backend API request

&#x20;   Backend->>DB: Read or update data

&#x20;   DB-->>Backend: Result

&#x20;   Backend-->>MCP: Tool result

&#x20;   MCP-->>Agent: Tool response

&#x20;   Agent-->>Backend: Conversational response

&#x20;   Backend-->>Frontend: Chat response

&#x20;   Frontend-->>User: Display result



&#x20;   User->>Frontend: Confirm order

&#x20;   Frontend->>Backend: Confirmation request

&#x20;   Backend->>Agent: Process confirmation

&#x20;   Agent->>MCP: Invoke place\_order

&#x20;   MCP->>Backend: Place confirmed order

&#x20;   Backend->>DB: Save order

&#x20;   DB-->>Backend: Order created

&#x20;   Backend-->>Frontend: Order result

&#x20;   Frontend-->>User: Display order status

```



\## 6. Order Confirmation and Safety



Twiggy Genie uses an explicit confirmation workflow.



1\. The user requests food.

2\. The agent identifies the requested dishes and constraints.

3\. The backend validates the requested items.

4\. The system generates an order preview.

5\. The user must explicitly confirm before placement.

6\. The backend creates the order only after confirmation.



Additional safeguards include:



\- Dietary preference checks.

\- Allergen restrictions.

\- Jain food preference checks.

\- Restaurant availability checks when adding items.

\- Budget and high-value order confirmation handling.

\- User-specific access controls for carts and orders.

\- Restrictions on cancelling orders that are no longer eligible.

\- Protection against untrusted instructions embedded in restaurant or dish data.



The backend remains responsible for enforcing business rules. AI-generated responses do not replace backend validation.



\## 7. Database Design



The application uses SQLite with SQLAlchemy ORM.



\### Main entities



| Entity | Table | Purpose |

|---|---|---|

| User | `users` | Stores user profile and authentication token |

| Restaurant | `restaurants` | Stores restaurant information |

| Dish | `dishes` | Stores menu items and food attributes |

| Cart | `carts` | Stores user shopping carts |

| CartItem | `cart\_items` | Stores dishes and quantities in carts |

| Order | `orders` | Stores order and confirmation information |

| OrderItem | `order\_items` | Stores items belonging to an order |



\### Entity relationships



```mermaid

erDiagram

&#x20;   User ||--o{ Cart : owns

&#x20;   User ||--o{ Order : places

&#x20;   Restaurant ||--o{ Dish : offers

&#x20;   Cart ||--o{ CartItem : contains

&#x20;   Dish ||--o{ CartItem : selected

&#x20;   Cart ||--o{ Order : referenced\_by

&#x20;   Order ||--o{ OrderItem : contains

```



\### Important relationships



\- A user can have multiple carts and orders.

\- A restaurant can offer multiple dishes.

\- A cart can contain multiple cart items.

\- Each cart item references a dish.

\- An order belongs to a user and references a cart.

\- An order can contain multiple order items.



Order items retain dish names and prices so that order details remain available independently of later menu changes.



\## 8. API Design



The backend exposes REST endpoints.



| Method | Endpoint | Purpose |

|---|---|---|

| POST | `/api/chat` | Process conversational requests |

| POST | `/api/eval/token` | Obtain a user token for the application |

| GET | `/api/cart` | Retrieve cart information |

| PUT | `/api/cart/items/{dish\_id}` | Update a cart item |

| POST | `/api/orders/preview` | Preview an order |

| POST | `/api/orders/place` | Place an order |

| GET | `/api/orders/{order\_id}` | Retrieve order information |

| POST | `/api/orders/{order\_id}/cancel` | Request order cancellation |

| POST | `/api/orders/reject` | Reject a pending order |



\## 9. Configuration



Configuration is managed through environment variables.



Backend and agent configuration:



\- `GEMINI\_API\_KEY`

\- `GEMINI\_MODEL`

\- `BACKEND\_URL`

\- `MCP\_URL`

\- `DATASET\_DIR`



Frontend configuration:



\- `VITE\_API\_URL`



Actual credentials and local configuration files must not be committed to the public repository.



\## 10. Testing Strategy



The project includes tests covering:



\- MCP tool schemas and execution.

\- Authentication and user isolation.

\- Dietary and allergen restrictions.

\- Closed restaurant ordering restrictions.

\- Cart quantity updates.

\- Order preview and confirmation.

\- Order rejection and cancellation.

\- High-value order confirmation.

\- Order status simulation.

\- Prompt-injection protection.



The official intent evaluation suite contains 40 intents. Complete evaluation results should be reported separately from individual component test results.



\## 11. Engineering Decisions and Trade-offs



\### MCP-based integration



MCP exposes application capabilities as reusable tools. This separates the food-ordering operations from the AI model and makes the backend accessible through an MCP-compatible client.



\### Backend-controlled validation



Business rules are enforced by the backend rather than relying only on AI-generated decisions. This reduces the risk of invalid orders and unauthorized operations.



\### SQLite



SQLite provides a lightweight database for local development and demonstration. A production deployment may require a managed database with persistent storage.



\### In-memory conversational state



Some agent-level convenience state, including the latest-order shortcut, is maintained in memory. It may not survive an agent restart. Explicit order IDs are the reliable alternative.



\### External AI dependency



Gemini provides natural-language

