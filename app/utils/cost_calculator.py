from sqlalchemy.orm import Session
from app import models

def calculate_cost_per_brick(batch_id: int, db: Session):
    batch = db.query(models.KilnBatch).filter(models.KilnBatch.id == batch_id).first()
    if not batch or batch.good_bricks_count == 0:
        return None

    # Material costs
    material_cost = sum(m.cost for m in batch.materials)

    # Labor costs
    labor_entries = db.query(models.LaborEntry).filter(models.LaborEntry.batch_id == batch_id).all()
    labor_cost = sum(l.total_pay for l in labor_entries)

    # Direct expenses
    expense_cost = sum(e.amount for e in batch.expenses)

    total_cost = material_cost + labor_cost + expense_cost
    cost_per_brick = total_cost / batch.good_bricks_count

    return {
        "batch_id": batch_id,
        "batch_code": batch.batch_code,
        "good_bricks": batch.good_bricks_count,
        "material_cost": round(material_cost, 2),
        "labor_cost": round(labor_cost, 2),
        "expense_cost": round(expense_cost, 2),
        "total_cost": round(total_cost, 2),
        "cost_per_brick": round(cost_per_brick, 4),
    }