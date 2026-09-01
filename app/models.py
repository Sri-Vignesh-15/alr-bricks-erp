from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Enum, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

class BatchStatus(str, enum.Enum):
    RAW = "RAW"
    DRYING = "DRYING"
    BAKING = "BAKING"
    FINISHED = "FINISHED"

class UserRole(str, enum.Enum):
    OWNER = "OWNER"
    SUPERVISOR = "SUPERVISOR"
    DRIVER = "DRIVER"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.DRIVER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class KilnBatch(Base):
    __tablename__ = "kiln_batches"
    id = Column(Integer, primary_key=True, index=True)
    batch_code = Column(String, unique=True, index=True)
    status = Column(Enum(BatchStatus), default=BatchStatus.RAW)
    start_date = Column(Date, nullable=False)
    estimated_completion = Column(Date)
    raw_bricks_count = Column(Integer, default=0)
    good_bricks_count = Column(Integer, default=0)
    wastage_count = Column(Integer, default=0)
    yield_percentage = Column(Float, default=0.0)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    materials = relationship("MaterialUsage", back_populates="batch")
    expenses = relationship("Expense", back_populates="batch")

class RawMaterial(Base):
    __tablename__ = "raw_materials"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    unit = Column(String, default="kg")
    current_stock = Column(Float, default=0.0)
    reorder_level = Column(Float, default=0.0)
    cost_per_unit = Column(Float, default=0.0)
    usages = relationship("MaterialUsage", back_populates="material")

class MaterialUsage(Base):
    __tablename__ = "material_usages"
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("kiln_batches.id"))
    material_id = Column(Integer, ForeignKey("raw_materials.id"))
    quantity_used = Column(Float, nullable=False)
    cost = Column(Float, default=0.0)
    batch = relationship("KilnBatch", back_populates="materials")
    material = relationship("RawMaterial", back_populates="usages")

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String)
    address = Column(Text)
    gst_number = Column(String)
    invoices = relationship("Invoice", back_populates="customer")
    trips = relationship("TripLog", back_populates="customer")

class TripLog(Base):
    __tablename__ = "trip_logs"
    id = Column(Integer, primary_key=True, index=True)
    driver_id = Column(Integer, ForeignKey("users.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"))
    batch_id = Column(Integer, ForeignKey("kiln_batches.id"))
    trip_date = Column(Date, nullable=False)
    bricks_delivered = Column(Integer, default=0)
    vehicle_number = Column(String)
    from_location = Column(String)
    to_location = Column(String)
    distance_km = Column(Float)
    fuel_cost = Column(Float, default=0.0)
    notes = Column(Text)
    invoice_generated = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    customer = relationship("Customer", back_populates="trips")
    expenses = relationship("TripExpense", back_populates="trip")

class TripExpense(Base):
    __tablename__ = "trip_expenses"
    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trip_logs.id"))
    description = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String, default="FUEL")
    trip = relationship("TripLog", back_populates="expenses")

class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, unique=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    trip_id = Column(Integer, ForeignKey("trip_logs.id"))
    issue_date = Column(Date, nullable=False)
    due_date = Column(Date)
    bricks_quantity = Column(Integer)
    rate_per_brick = Column(Float)
    total_amount = Column(Float)
    paid_amount = Column(Float, default=0.0)
    status = Column(String, default="PENDING")  # PENDING, PARTIAL, PAID, OVERDUE
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    customer = relationship("Customer", back_populates="invoices")

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("kiln_batches.id"), nullable=True)
    category = Column(String, nullable=False)  # SALARY, UTILITY, MAINTENANCE, WOOD, MISC
    description = Column(String)
    amount = Column(Float, nullable=False)
    expense_date = Column(Date, nullable=False)
    receipt_url = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    batch = relationship("KilnBatch", back_populates="expenses")

class LaborEntry(Base):
    __tablename__ = "labor_entries"
    id = Column(Integer, primary_key=True, index=True)
    worker_name = Column(String, nullable=False)
    work_type = Column(String)  # MOLDING, LOADING, UNLOADING, KILN_FEEDING
    batch_id = Column(Integer, ForeignKey("kiln_batches.id"), nullable=True)
    work_date = Column(Date, nullable=False)
    pieces_count = Column(Integer, default=0)
    rate_per_piece = Column(Float, default=0.0)
    fixed_wage = Column(Float, default=0.0)
    total_pay = Column(Float, default=0.0)