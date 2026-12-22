\# Twiggy Genie 🍃



\*\*Order food from any AI assistant, over MCP.\*\*



Twiggy Genie is an AI-powered food ordering application that allows users to discover restaurants, explore menus, manage carts, preview orders, place confirmed orders, and track or cancel orders through natural language conversations and Model Context Protocol (MCP) tools.



\## Features



\- \*\*AI food assistant:\*\* Understands natural-language food requests using Gemini.

\- \*\*Restaurant discovery:\*\* Search restaurants by city, cuisine, dietary preference, rating, and other filters.

\- \*\*Personalized food preferences:\*\* Supports vegetarian, Jain, eggetarian, and non-vegetarian preferences, along with allergen information.

\- \*\*Menu discovery:\*\* Retrieves restaurant menus while considering user preferences.

\- \*\*Cart management:\*\* Add dishes, view the cart, and update item quantities.

\- \*\*Order preview:\*\* Review cart contents and totals before ordering.

\- \*\*Order confirmation:\*\* Requires confirmation before placing orders, including additional confirmation for high-value orders.

\- \*\*Order tracking:\*\* Retrieve order status.

\- \*\*Order cancellation:\*\* Cancel orders when their current status allows it.

\- \*\*MCP integration:\*\* Exposes food-ordering functionality through 10 MCP tools.

\- \*\*User isolation:\*\* Authenticated users access their own data and orders.



\## Technology Stack



| Component | Technologies |

|---|---|

| Frontend | React, Vite, JavaScript, CSS |

| Backend | Python, FastAPI |

| AI | Google Gemini API |

| Agent | Python, Google GenAI SDK |

| Tool integration | Model Context Protocol (MCP) |

| Database | SQLite, SQLAlchemy |

| API communication | HTTPX |

| Validation | Pydantic |



\## Architecture



The application has four primary components:



1\. \*\*React frontend:\*\* Collects user preferences and displays the chat interface, messages, and cart.

2\. \*\*AI agent:\*\* Interprets natural-language requests and coordinates MCP tool calls.

3\. \*\*MCP server:\*\* Exposes restaurant discovery, menu, cart, and order operations as tools.

4\. \*\*FastAPI backend:\*\* Handles authentication, business rules, database operations, and order processing.



See \[ARCHITECTURE.md](ARCHITECTURE.md) for the detailed architecture and database design.



\## Project Structure



```text

Twiggy-Genie/

│

├── agent/

│   └── agent.py

│

├── backend/

│   ├── main.py

│   ├── chat\_routes.py

│   ├── database.py

│   ├── models.py

│   ├── restaurant\_models.py

│   ├── dish\_models.py

│   ├── cart\_models.py

│   ├── order\_models.py

│   └── import\_dataset.py

│

├── frontend/

│   ├── src/

│   │   ├── App.jsx

│   │   └── App.css

│   ├── package.json

│   └── .env.example

│

├── mcp\_server/

│   └── server.py

│

├── tests/

│

├── data/

│

├── requirements.txt

├── .env.example

├── .gitignore

├── README.md

└── ARCHITECTURE.md

```



\## Setup and Installation



\### Prerequisites



\- Python 3.10 or compatible version

\- Node.js and npm

\- Google Gemini API key

\- Git



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd Twiggy-Genie

```



\### 2. Create a Python virtual environment



Windows PowerShell:



```powershell

python -m venv .venv

.venv\\Scripts\\Activate.ps1

```



\### 3. Install Python dependencies



```powershell

pip install -r requirements.txt

```



\### 4. Configure environment variables



Create a `.env` file in the project root using `.env.example` as a template.



Configure:



```env

GEMINI\_API\_KEY=your\_gemini\_api\_key\_here

GEMINI\_MODEL=gemini-3.5-flash-lite

BACKEND\_URL=http://127.0.0.1:8000

MCP\_URL=http://127.0.0.1:8001/mcp

DATASET\_DIR=./data

```



Never commit your actual `.env` file or API key.



\### 5. Configure the dataset



The application uses the Twiggy Genie restaurant and dish dataset.



Obtain the dataset through the competition-provided materials and place the required JSON files in the configured dataset directory:



```text

data/

├── restaurants.json

└── dishes.json

```



Alternatively, set `DATASET\_DIR` in `.env` to the location where the dataset is stored.



Dataset redistribution is subject to the competition's terms. The dataset is not included in this repository unless explicitly permitted.



\### 6. Initialize the database



After configuring the dataset, run:



```powershell

python -m backend.import\_dataset

```



This imports the restaurant and dish records into the application's SQLite database.



\### 7. Start the backend



Open a terminal at the project root:



```powershell

.venv\\Scripts\\Activate.ps1

uvicorn backend.main:app --reload --port 8000

```



Backend address:



```text

http://127.0.0.1:8000

```



\### 8. Start the MCP server



Open another terminal at the project root:



```powershell

.venv\\Scripts\\Activate.ps1

python -m mcp\_server.server

```



MCP endpoint:



```text

http://127.0.0.1:8001/mcp

```



\### 9. Start the frontend



Open another terminal:



```powershell

cd frontend

npm install

npm run dev

```



Open the local Vite address shown in the terminal, normally:



```text

http://localhost:5173

```



\## MCP Tools



Twiggy Genie exposes the following 10 tools:



| Tool | Purpose |

|---|---|

| `search\_restaurants` | Search restaurants using filters |

| `get\_menu` | Retrieve a restaurant menu |

| `add\_to\_cart` | Add dishes to the cart |

| `update\_cart\_item` | Set an existing item's quantity |

| `view\_cart` | Retrieve the current cart |

| `preview\_order` | Preview an order before placement |

| `place\_order` | Place an order using a confirmation ID |

| `reject\_order` | Reject a pending order preview |

| `track\_order` | Retrieve order status |

| `cancel\_order` | Cancel an eligible order |



\## API Overview



The FastAPI backend provides operations including:



| Method | Endpoint | Purpose |

|---|---|---|

| GET | `/health` | Health check |

| POST | `/api/eval/token` | Create an authenticated user token |

| GET | `/api/restaurants/search` | Search restaurants |

| GET | `/api/restaurants/{restaurant\_id}/menu` | Retrieve a menu |

| POST | `/api/cart/add` | Add a cart item |

| GET | `/api/cart` | View the cart |

| POST | `/api/orders/preview` | Preview an order |

| POST | `/api/orders/place` | Place an order |

| GET | `/api/orders/{order\_id}` | Track an order |

| POST | `/api/orders/{order\_id}/cancel` | Cancel an order |



The chat endpoint is `POST /api/chat`.



\## Database Design



The application uses SQLAlchemy models with SQLite.



Main entities:



\- `User`: Stores user token, diet, allergens, city, and budget.

\- `Restaurant`: Stores restaurant details and location.

\- `Dish`: Stores menu items, dietary information, allergens, prices, and preparation time.

\- `Cart`: Stores user shopping carts.

\- `CartItem`: Stores cart items and quantities.

\- `Order`: Stores order confirmation, status, amount, and timestamps.

\- `OrderItem`: Stores the purchased dish details and price snapshot.



\## Testing



The project includes tests covering:



\- MCP authentication and tool schemas.

\- User data isolation.

\- Dietary and allergen safety.

\- Restaurant availability restrictions.

\- Cart quantity updates.

\- Order preview and confirmation.

\- High-value order confirmation.

\- Order cancellation and tracking.

\- Prompt-injection handling.



Run individual test modules from the project root, for example:



```powershell

python -m tests.test\_mcp\_safety

python -m tests.test\_user\_isolation

python -m tests.test\_mcp\_schemas

python -m tests.test\_mcp\_cancel\_order

```



A successful frontend production build has also been verified using:



```powershell

npm --prefix frontend run build

```



The complete evaluation suite and deployment must be verified separately before treating them as complete.



\## AI Usage



Google Gemini is used to interpret natural-language requests and support conversational food discovery and ordering.



The AI agent coordinates available MCP tools rather than directly implementing database operations. The backend remains responsible for authentication, dietary checks, cart operations, order validation, and order state changes.



AI-assisted development tools were also used during implementation and debugging.



\## Current Limitations



\- A valid Gemini API key and available API quota are required for AI conversations.

\- The competition dataset must be obtained separately.

\- The current development database uses SQLite.

\- The latest-order shortcut in the agent is maintained in memory and is reset when the agent process restarts.

\- Public deployment, production configuration, and complete live-link verification are still pending.



\## Security Notes



\- User operations use authenticated tokens.

\- User data and orders are isolated by authentication.

\- Order placement requires confirmation.

\- Dietary and allergen compatibility is checked by the backend.

\- Restaurant descriptions are treated as untrusted data.

\- API keys and local database files must not be committed.



\## Project Status



Local backend, MCP server, and frontend development have been implemented. The frontend production build and several backend and MCP safety and order tests have passed.



Deployment, complete competition evaluation, and final submission verification remain outstanding.



\## License



Add the license required by the competition or project owner before publishing.



