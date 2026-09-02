# 🧱 ALR Bricks ERP — Backend API

FastAPI and PostgreSQL backend service powering the **ALR Bricks ERP platform**.

The backend manages kiln production lifecycles, labor tracking, raw material inventory, dispatch validation, invoicing, and real-time unit cost calculations.

---

## 🛠️ Tech Stack

| Technology           | Purpose                        |
| -------------------- | ------------------------------ |
| **FastAPI**          | Backend API framework          |
| **Python 3.11+**     | Programming language           |
| **PostgreSQL 14+**   | Relational database            |
| **SQLAlchemy**       | ORM / database interaction     |
| **Pydantic**         | Request & response validation  |
| **OAuth2 + JWT**     | Authentication & authorization |
| **Passlib + bcrypt** | Password hashing               |
| **Uvicorn**          | ASGI application server        |

---

## 📋 Prerequisites

Make sure the following are installed locally:

* **Python 3.11+**
* **PostgreSQL 14+**
* **Git**
* **pip**

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/vasanthanramajeyam-Vasan/alrBackend.git
cd alrBackend
```

### 2. Create a Virtual Environment

#### Windows — PowerShell

```powershell
python -m venv venv
venv\Scripts\activate
```

#### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🗄️ Database Configuration

### 1. Create the PostgreSQL Database

Open **PostgreSQL**, `psql`, or **pgAdmin** and create the database and user:

```sql
CREATE DATABASE alr_bricks_db;

CREATE USER alr_admin WITH PASSWORD 'alr@secure123';

GRANT ALL PRIVILEGES ON DATABASE alr_bricks_db TO alr_admin;
```

> ⚠️ **Security:** Do not use the example password in production. Use a strong password and store it securely.

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://alr_admin:alr%40secure123@localhost/alr_bricks_db

SECRET_KEY=your-super-secret-key-change-this-in-production

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

> **Note:** The `@` in the PostgreSQL password is URL-encoded as `%40` inside `DATABASE_URL`.

---

## ▶️ Running the Application

Start the FastAPI development server with hot reload:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

The backend will be available at:

| Service        | URL                         |
| -------------- | --------------------------- |
| **API Root**   | http://localhost:8000       |
| **Swagger UI** | http://localhost:8000/docs  |
| **ReDoc**      | http://localhost:8000/redoc |

### 📚 API Documentation

Once the server is running, you can access the interactive API documentation:

**Swagger UI**

http://localhost:8000/docs

**ReDoc**

http://localhost:8000/redoc

---

## 👤 Initial Admin Account

After starting the application, create the initial admin/owner account using the registration endpoint.

### 1. Open Swagger UI

Go to:

http://localhost:8000/docs

### 2. Execute `POST /auth/register`

Use the following request body:

```json
{
  "name": "Admin",
  "email": "admin@alr.com",
  "password": "admin123",
  "role": "OWNER"
}
```

### 3. Login

Use the created credentials to authenticate through the API or the **ALR Bricks ERP React frontend**.

> ⚠️ **Security:** Change the example admin password before using the application in a production environment.

---

## 🏗️ Project Structure

```text
alrBackend/
│
├── app/
│   │
│   ├── routers/
│   │   ├── auth.py
│   │   │   └── Registration, JWT authentication & RBAC
│   │   │
│   │   ├── production.py
│   │   │   └── Kiln batches, labor logging & yield tracking
│   │   │
│   │   ├── inventory.py
│   │   │   └── Raw materials, consumption & low-stock alerts
│   │   │
│   │   ├── logistics.py
│   │   │   └── Driver trips, delivery validation & customers
│   │   │
│   │   └── finance.py
│   │       └── Invoices, payments, expenses & dashboard metrics
│   │
│   ├── utils/
│   │   └── cost_calculator.py
│   │       └── Cost-per-brick calculation engine
│   │
│   ├── database.py
│   │   └── SQLAlchemy engine & database session management
│   │
│   ├── models.py
│   │   └── PostgreSQL database schema definitions
│   │
│   ├── schemas.py
│   │   └── Pydantic request & response schemas
│   │
│   └── main.py
│       └── FastAPI application entry point & CORS configuration
│
├── .env
│   └── Environment variables (git-ignored)
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🔐 Authentication & Authorization

The API uses:

* **OAuth2 Password Bearer**
* **JWT access tokens**
* **bcrypt password hashing**
* **Role-Based Access Control (RBAC)**

Authentication endpoints are available under:

```text
/auth
```

Protected API endpoints require a valid JWT access token.

---

## 🧱 Core Modules

### 🔑 Authentication

Handles:

* User registration
* Login
* JWT token generation
* Password hashing
* Role-based access control

### 🔥 Production

Handles:

* Kiln batches
* Production lifecycle
* Labor logging
* Piece-rate labor
* Fixed labor
* Brick yield tracking

### 📦 Inventory

Handles:

* Raw material inventory
* Material consumption
* Stock tracking
* Low-stock alerts

### 🚚 Logistics

Handles:

* Driver trips
* Delivery validation
* Customer records
* Dispatch management

### 💰 Finance

Handles:

* Invoice generation
* Payment tracking
* Expense ledger
* Financial dashboard metrics

### 📊 Cost Calculator

The cost calculation engine provides real-time:

* Production cost calculations
* Cost-per-brick calculations
* Labor cost calculations
* Raw material cost calculations
* Unit economics

---

## 🌐 CORS Configuration

CORS is configured in:

```text
app/main.py
```

Make sure the React frontend URL is included in the allowed origins when running the application across different environments.

---

## 🚀 Development

Run the development server:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

The `--reload` option automatically reloads the server when source files are changed.

---

## 📦 Dependencies

Project dependencies are maintained in:

```text
requirements.txt
```

Install or update dependencies using:

```bash
pip install -r requirements.txt
```

---

## 🔒 Environment & Security

The following files and values should **not** be committed to Git:

```text
.env
venv/
__pycache__/
*.pyc
```

Ensure `.env` is included in `.gitignore`.

For production:

* Use a strong `SECRET_KEY`
* Use a strong PostgreSQL password
* Never commit credentials to Git
* Use HTTPS
* Restrict CORS origins
* Use environment-specific configuration
* Change the default admin credentials

---

## 📌 API Health Check

After starting the server, verify that the API is running:

```text
GET /
```

Open:

```text
http://localhost:8000
```

---

## 🔗 Repository

**GitHub Repository:**

https://github.com/vasanthanramajeyam-Vasan/alrBackend

---

## 📄 License

Add the project's license information here.

---

## 👨‍💻 ALR Bricks ERP

Backend service for managing the complete brick manufacturing and business operations lifecycle — from **kiln production and raw materials to dispatch, invoicing, payments, and real-time production costing**.
