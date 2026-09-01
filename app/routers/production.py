from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, schemas
from app.database import get_db
from app.routers.auth import require_supervisor, require_owner, require_driver
from app.utils.cost_calculator import calculate_cost_per_brick
from typing import List

router = APIRouter(prefix="/production", tags=["Production"])


# ── Batches ───────────────────────────────────────────────

# Driver needs read access — for the trip logging dropdown
@router.get("/batches", response_model=List[schemas.KilnBatchOut])
def list_batches(
    db: Session = Depends(get_db),
    current_user=Depends(require_driver)       # ← changed from require_supervisor
):
    return db.query(models.KilnBatch).order_by(
        models.KilnBatch.created_at.desc()
    ).all()


# Only Supervisor+ can create batches
@router.post("/batches", response_model=schemas.KilnBatchOut)
def create_batch(
    batch: schemas.KilnBatchCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    db_batch = models.KilnBatch(**batch.dict())
    db.add(db_batch)
    db.commit()
    db.refresh(db_batch)
    return db_batch


# Only Supervisor+ can update batches
@router.patch("/batches/{batch_id}", response_model=schemas.KilnBatchOut)
def update_batch(
    batch_id: int,
    update: schemas.KilnBatchUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    batch = db.query(models.KilnBatch).filter(
        models.KilnBatch.id == batch_id
    ).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    update_data = update.dict(exclude_unset=True, exclude_none=True)
    for key, val in update_data.items():
        setattr(batch, key, val)

    if batch.raw_bricks_count > 0 and batch.good_bricks_count > 0:
        batch.yield_percentage = round(
            (batch.good_bricks_count / batch.raw_bricks_count) * 100, 2
        )

    db.commit()
    db.refresh(batch)
    return batch


# Only Owner can see cost analysis
@router.get("/batches/{batch_id}/cost-analysis")
def get_cost_analysis(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)
):
    result = calculate_cost_per_brick(batch_id, db)
    if not result:
        raise HTTPException(
            status_code=400,
            detail="Batch not finalized yet or no good bricks recorded."
        )
    return result


# ── Labor ─────────────────────────────────────────────────

# Only Supervisor+ can add labor entries
@router.post("/labor", response_model=schemas.LaborEntryOut)
def add_labor(
    entry: schemas.LaborEntryCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    total_pay = (entry.pieces_count * entry.rate_per_piece) + entry.fixed_wage
    db_entry = models.LaborEntry(**entry.dict(), total_pay=total_pay)
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry


# Only Supervisor+ can view labor entries
@router.get("/labor", response_model=List[schemas.LaborEntryOut])
def list_labor(
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    return db.query(models.LaborEntry).order_by(
        models.LaborEntry.work_date.desc()
    ).all()

@router.delete("/batches/{batch_id}")
def delete_batch(
    batch_id: int, 
    db: Session = Depends(get_db), 
    current_user = Depends(require_supervisor)
):
    # 1. Fetch the batch
    batch = db.query(models.KilnBatch).filter(models.KilnBatch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    # 2. Check if delivery trips exist for this batch
    linked_trips = db.query(models.TripLog).filter(models.TripLog.batch_id == batch_id).first()
    if linked_trips:
        raise HTTPException(
            status_code=400, 
            detail="Cannot delete this batch because delivery trips have already been logged for it."
        )

    # 3. Clean up child records (material usage, labor entries, expenses) linked to this batch
    db.query(models.MaterialUsage).filter(models.MaterialUsage.batch_id == batch_id).delete()
    db.query(models.LaborEntry).filter(models.LaborEntry.batch_id == batch_id).delete()
    db.query(models.Expense).filter(models.Expense.batch_id == batch_id).delete()

    # 4. Delete the batch safely
    db.delete(batch)
    db.commit()

    return {"message": f"Batch {batch.batch_code} deleted successfully"}

@router.delete("/labor/{labor_id}")
def delete_labor(
    labor_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)
):
    entry = db.query(models.LaborEntry).filter(models.LaborEntry.id == labor_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Labor entry not found")
    db.delete(entry)
    db.commit()
    return {"message": "Labor entry deleted"}