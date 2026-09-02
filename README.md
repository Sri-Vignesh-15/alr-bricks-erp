# 🧱 ALR Bricks ERP — Backend API

FastAPI and PostgreSQL backend service powering the ALR Bricks ERP platform. It manages kiln production lifecycles, labor tracking (piece-rate and fixed), raw material inventory, dispatch validations, invoicing, and real-time unit cost calculations.

---

## 🛠️ Tech Stack

* **Framework**: FastAPI (Python 3.11+)
* **Database**: PostgreSQL
* **ORM**: SQLAlchemy
* **Authentication**: OAuth2 Password Bearer with JWT tokens & Passlib (bcrypt)
* **ASGI Server**: Uvicorn

---

## 📋 Prerequisites

Ensure you have the following installed locally:
* **Python 3.11+**[cite: 1]
* **PostgreSQL 14+**[cite: 1]
* **Git**[cite: 1]

---

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/vasanthanramajeyam-Vasan/alrBackend.git](https://github.com/vasanthanramajeyam-Vasan/alrBackend.git)
cd alrBackend

### 2. Set Up Virtual Environment
Windows (PowerShell):
python -m venv venv
venv\Scripts\activate

macOS / Linux:
python3 -m venv venv
source venv/bin/activate

### 3. Install Dependencies
pip install -r requirements.txt

🗄️ Database Configuration

1. Open PostgreSQL (psql or pgAdmin) and create the database along with the role:
CREATE DATABASE alr_bricks_db;
CREATE USER alr_admin WITH PASSWORD 'alr@secure123';
GRANT ALL PRIVILEGES ON DATABASE alr_bricks_db TO alr_admin;

2. Create a .env file in the root directory:
DATABASE_URL=postgresql://alr_admin:alr@secure123@localhost/alr_bricks_db
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

▶️ Running the Application
Start the development server with hot-reload enabled:
    python -m uvicorn app.main:app --reload --port 8000

API Root: http://localhost:8000

Interactive Swagger UI: http://localhost:8000/docs

ReDoc Documentation: http://localhost:8000/redoc

👤 Initial Admin Account
1. Open http://localhost:8000/docs in your browser.

2. Execute the POST /auth/register endpoint with the following payload:
{
  "name": "Admin",
  "email": "admin@alr.com",
  "password": "admin123",
  "role": "OWNER"
}

3. Use these credentials to log in on the React frontend application.
alrBackend/
├── app/
│   ├── routers/
│   │   ├── auth.py         # Registration, JWT authentication, and RBAC
│   │   ├── production.py   # Kiln batches, labor logging, yield tracking
│   │   ├── inventory.py    # Raw materials, consumption, low-stock alerts
│   │   ├── logistics.py    # Driver trips, delivery validation, customer records
│   │   └── finance.py      # Invoices, payments, expense ledger, dashboard metrics
│   ├── utils/
│   │   └── cost_calculator.py # Cost-per-brick calculation engine
│   ├── database.py         # SQLAlchemy engine and DB session generator
│   ├── models.py           # PostgreSQL database schema definitions
│   ├── schemas.py          # Pydantic data validation contracts
│   └── main.py             # FastAPI entry point & CORS configuration
├── .env                    # Environment variables (git-ignored)
├── .gitignore
├── requirements.txt
└── README.md