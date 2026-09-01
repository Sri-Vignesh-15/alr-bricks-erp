from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, schemas
from app.database import get_db
from app.routers.auth import require_owner          # ← single clean import
from typing import List
from datetime import date, datetime
import random, string

router = APIRouter(prefix="/finance", tags=["Finance"])


def generate_invoice_number():
    suffix = ''.join(random.choices(string.digits, k=6))
    return f"ALR-{datetime.now().year}-{suffix}"


# ── Invoices ─────────────────────────────────────────────

@router.post("/invoices", response_model=schemas.InvoiceOut)
def create_invoice(
    invoice: schemas.InvoiceCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)            # ← was get_current_user
):
    total = invoice.bricks_quantity * invoice.rate_per_brick
    db_inv = models.Invoice(
        invoice_number=generate_invoice_number(),
        customer_id=invoice.customer_id,
        trip_id=invoice.trip_id,
        issue_date=invoice.issue_date,
        due_date=invoice.due_date,
        bricks_quantity=invoice.bricks_quantity,
        rate_per_brick=invoice.rate_per_brick,
        total_amount=total
    )
    trip = db.query(models.TripLog).filter(
        models.TripLog.id == invoice.trip_id
    ).first()
    if trip:
        trip.invoice_generated = True
    db.add(db_inv)
    db.commit()
    db.refresh(db_inv)
    return db_inv


@router.get("/invoices", response_model=List[schemas.InvoiceOut])
def list_invoices(
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)            # ← was get_current_user
):
    return db.query(models.Invoice).order_by(
        models.Invoice.created_at.desc()
    ).all()


@router.patch("/invoices/{invoice_id}/payment")
def record_payment(
    invoice_id: int,
    amount: float,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)            # ← was get_current_user
):
    inv = db.query(models.Invoice).filter(
        models.Invoice.id == invoice_id
    ).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    inv.paid_amount += amount
    inv.status = "PAID" if inv.paid_amount >= inv.total_amount else "PARTIAL"
    db.commit()
    return {"message": "Payment recorded", "status": inv.status}


# ── Expenses ─────────────────────────────────────────────

@router.post("/expenses", response_model=schemas.ExpenseOut)
def add_expense(
    expense: schemas.ExpenseCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)            # ← was get_current_user
):
    db_exp = models.Expense(**expense.dict())
    db.add(db_exp)
    db.commit()
    db.refresh(db_exp)
    return db_exp


@router.get("/expenses")
def list_expenses(
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)            # ← was get_current_user
):
    expenses = db.query(models.Expense).order_by(
        models.Expense.expense_date.desc()
    ).all()

    result = []
    for exp in expenses:
        batch_code = None
        if exp.batch_id:
            batch = db.query(models.KilnBatch).filter(
                models.KilnBatch.id == exp.batch_id
            ).first()
            batch_code = batch.batch_code if batch else None

        result.append({
            "id":           exp.id,
            "batch_id":     exp.batch_id,
            "batch_code":   batch_code,
            "category":     exp.category,
            "description":  exp.description,
            "amount":       exp.amount,
            "expense_date": exp.expense_date,
        })

    return result


# ── Dashboard ─────────────────────────────────────────────

@router.get("/dashboard-stats", response_model=schemas.DashboardStats)
def dashboard_stats(
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)            # ← was get_current_user
):
    today       = date.today()
    month_start = today.replace(day=1)

    batches        = db.query(models.KilnBatch).all()
    active         = [b for b in batches if b.status in ["RAW", "DRYING", "BAKING"]]
    finished_stock = sum(b.good_bricks_count for b in batches if b.status == "FINISHED")

    revenue        = db.query(models.Invoice).filter(
                         models.Invoice.issue_date >= month_start
                     ).all()
    total_revenue  = sum(i.total_amount for i in revenue)

    expenses       = db.query(models.Expense).filter(
                         models.Expense.expense_date >= month_start
                     ).all()
    total_expenses = sum(e.amount for e in expenses)

    pending        = db.query(models.Invoice).filter(
                         models.Invoice.status.in_(["PENDING", "PARTIAL"])
                     ).count()

    low_stock      = db.query(models.RawMaterial).filter(
                         models.RawMaterial.current_stock <= models.RawMaterial.reorder_level
                     ).count()

    return {
        "total_batches":        len(batches),
        "active_batches":       len(active),
        "finished_stock":       finished_stock,
        "total_revenue_month":  total_revenue,
        "total_expenses_month": total_expenses,
        "pending_invoices":     pending,
        "low_stock_materials":  low_stock,
    }

@router.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)
):
    exp = db.query(models.Expense).filter(models.Expense.id == expense_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(exp)
    db.commit()
    return {"message": "Expense deleted"}

@router.delete("/invoices/{invoice_id}")
def delete_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)
):
    inv = db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    db.delete(inv)
    db.commit()
    return {"message": "Invoice deleted"}