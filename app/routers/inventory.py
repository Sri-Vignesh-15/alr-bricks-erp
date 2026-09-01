from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, schemas
from app.database import get_db
from app.routers.auth import require_supervisor, require_owner   # ← single clean import
from typing import List

router = APIRouter(prefix="/inventory", tags=["Inventory"])


# ── Materials ─────────────────────────────────────────────

# Supervisor+ can view materials
@router.get("/materials", response_model=List[schemas.RawMaterialOut])
def list_materials(
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    return db.query(models.RawMaterial).all()


# Supervisor+ can add materials
@router.post("/materials", response_model=schemas.RawMaterialOut)
def add_material(
    material: schemas.RawMaterialCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    db_mat = models.RawMaterial(**material.dict())
    db.add(db_mat)
    db.commit()
    db.refresh(db_mat)
    return db_mat


# Owner only can delete materials
@router.delete("/materials/{material_id}")
def delete_material(
    material_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)
):
    material = db.query(models.RawMaterial).filter(
        models.RawMaterial.id == material_id
    ).first()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")

    # Delete linked usage records first — prevents foreign key 500 error
    db.query(models.MaterialUsage).filter(
        models.MaterialUsage.material_id == material_id
    ).delete(synchronize_session=False)

    db.delete(material)
    db.commit()
    return {"message": f"Material {material.name} deleted"}


# ── Usage ─────────────────────────────────────────────────

# Supervisor+ can log usage
@router.post("/usage")
def log_usage(
    usage: schemas.MaterialUsageCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    material = db.query(models.RawMaterial).filter(
        models.RawMaterial.id == usage.material_id
    ).first()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    if material.current_stock < usage.quantity_used:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    cost = usage.quantity_used * material.cost_per_unit
    material.current_stock -= usage.quantity_used

    db_usage = models.MaterialUsage(
        batch_id=usage.batch_id,
        material_id=usage.material_id,
        quantity_used=usage.quantity_used,
        cost=cost
    )
    db.add(db_usage)
    db.commit()
    return {"message": "Usage logged", "cost": cost}


# ── Low stock alert ───────────────────────────────────────

# Supervisor+ can view low stock
@router.get("/low-stock", response_model=List[schemas.RawMaterialOut])
def low_stock_alert(
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    return db.query(models.RawMaterial).filter(
        models.RawMaterial.current_stock <= models.RawMaterial.reorder_level
    ).all()