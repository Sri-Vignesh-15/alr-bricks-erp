from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date, datetime
from app.models import BatchStatus, UserRole

# --- Auth ---
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.DRIVER

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: UserRole
    class Config: from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserOut

# --- Kiln Batch ---
class KilnBatchCreate(BaseModel):
    batch_code:           str
    start_date:           date
    estimated_completion: Optional[date] = None
    raw_bricks_count:     int
    notes:                Optional[str] = None

    class Config:
        extra = "ignore"

class KilnBatchUpdate(BaseModel):
    status: Optional[BatchStatus] = None
    good_bricks_count: Optional[int] = None
    wastage_count: Optional[int] = None
    estimated_completion: Optional[date] = None
    notes: Optional[str] = None

    class Config:
        extra = "ignore"   # ← ignores any extra fields sent from frontend

class KilnBatchOut(BaseModel):
    id: int
    batch_code: str
    status: BatchStatus
    start_date: date
    estimated_completion: Optional[date]
    raw_bricks_count: int
    good_bricks_count: int
    wastage_count: int
    yield_percentage: float
    notes: Optional[str]
    class Config: from_attributes = True

# --- Material ---
class RawMaterialCreate(BaseModel):
    name: str
    unit: str = "kg"
    current_stock: float
    reorder_level: float
    cost_per_unit: float

class RawMaterialOut(BaseModel):
    id: int
    name: str
    unit: str
    current_stock: float
    reorder_level: float
    cost_per_unit: float
    class Config: from_attributes = True

class MaterialUsageCreate(BaseModel):
    batch_id: int
    material_id: int
    quantity_used: float

# --- Customer ---
class CustomerCreate(BaseModel):
    name: str
    phone: Optional[str]
    address: Optional[str]
    gst_number: Optional[str]

class CustomerOut(BaseModel):
    id: int
    name: str
    phone: Optional[str]
    address: Optional[str]
    class Config: from_attributes = True

# --- Trip ---
class TripLogCreate(BaseModel):
    customer_id: int
    batch_id: int
    trip_date: date
    bricks_delivered: int
    vehicle_number: Optional[str]
    from_location: Optional[str]
    to_location: Optional[str]
    distance_km: Optional[float]
    fuel_cost: Optional[float]
    notes: Optional[str]

class TripLogOut(BaseModel):
    id: int
    trip_date: date
    bricks_delivered: int
    vehicle_number: Optional[str]
    from_location: Optional[str]
    to_location: Optional[str]
    invoice_generated: bool
    customer: Optional[CustomerOut] = None
    class Config: from_attributes = True

# --- Invoice ---
class InvoiceCreate(BaseModel):
    customer_id: int
    trip_id: int
    issue_date: date
    due_date: Optional[date]
    bricks_quantity: int
    rate_per_brick: float

class InvoiceOut(BaseModel):
    id: int
    invoice_number: str
    issue_date: date
    due_date: Optional[date]
    total_amount: float
    paid_amount: float
    status: str
    customer: CustomerOut
    class Config: from_attributes = True

# --- Expense ---
class ExpenseCreate(BaseModel):
    batch_id:     Optional[int] = None
    category:     str
    description:  Optional[str] = None
    amount:       float
    expense_date: date

    class Config:
        extra = "ignore"

class ExpenseOut(BaseModel):
    id:           int
    batch_id:     Optional[int] = None
    batch_code:   Optional[str] = None      # ← add this
    category:     str
    description:  Optional[str] = None
    amount:       float
    expense_date: date

    class Config:
        from_attributes = True

# --- Labor ---
class LaborEntryCreate(BaseModel):
    worker_name: str
    work_type: str
    batch_id: Optional[int]
    work_date: date
    pieces_count: int = 0
    rate_per_piece: float = 0.0
    fixed_wage: float = 0.0

class LaborEntryOut(BaseModel):
    id: int
    worker_name: str
    work_type: str
    work_date: date
    total_pay: float
    class Config: from_attributes = True

# --- Dashboard ---
class DashboardStats(BaseModel):
    total_batches: int
    active_batches: int
    finished_stock: int
    total_revenue_month: float
    total_expenses_month: float
    pending_invoices: int
    low_stock_materials: int