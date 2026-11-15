from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, schemas
from app.database import get_db
from app.routers.auth import require_supervisor, require_driver, require_owner  # ← added require_owner
from typing import List

router = APIRouter(prefix="/logistics", tags=["Logistics"])


# ── Customers ─────────────────────────────────────────────

# Driver+ can READ customers — needed for trip dropdown
@router.get("/customers", response_model=List[schemas.CustomerOut])
def list_customers(
    db: Session = Depends(get_db),
    current_user=Depends(require_driver)
):
    return db.query(models.Customer).all()


# Supervisor+ can CREATE customers
@router.post("/customers", response_model=schemas.CustomerOut)
def add_customer(
    customer: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_supervisor)
):
    db_cust = models.Customer(**customer.dict())
    db.add(db_cust)
    db.commit()
    db.refresh(db_cust)
    return db_cust


@router.delete("/trips/{trip_id}")
def delete_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_owner)
):
    trip = db.query(models.TripLog).filter(
        models.TripLog.id == trip_id
    ).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    if trip.invoice_generated:
        raise HTTPException(status_code=400, detail="Cannot delete an invoiced trip")

    db.delete(trip)
    db.commit()
    return {"message": f"Trip #{trip.id} deleted"}


# ── Trips ─────────────────────────────────────────────────

# Driver+ can READ trips
@router.get("/trips", response_model=List[schemas.TripLogOut])
def list_trips(
    db: Session = Depends(get_db),
    current_user=Depends(require_driver)
):
    return db.query(models.TripLog).order_by(
        models.TripLog.trip_date.desc()
    ).all()


# Driver+ can LOG trips
@router.post("/trips", response_model=schemas.TripLogOut)
def log_trip(
    trip: schemas.TripLogCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_driver)
):
    batch = db.query(models.KilnBatch).filter(
        models.KilnBatch.id == trip.batch_id
    ).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    if trip.bricks_delivered > batch.good_bricks_count:
        raise HTTPException(
            status_code=400,
            detail="Dispatching more bricks than available finished goods"
        )
    batch.good_bricks_count -= trip.bricks_delivered
    db_trip = models.TripLog(**trip.dict(), driver_id=current_user.id)
    db.add(db_trip)
    db.commit()
    db.refresh(db_trip)
    return db_trip


# Owner only can DELETE trips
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

    # Delete linked usage records first
    db.query(models.MaterialUsage).filter(
        models.MaterialUsage.material_id == material_id
    ).delete(synchronize_session=False)

    db.delete(material)
    db.commit()
    return {"message": f"Material {material.name} deleted"}