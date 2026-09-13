from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import models
import schemas


router = APIRouter(
    prefix="/vehicles",
    tags=["Vehicles"]
)


# =========================
# CREATE VEHICLE
# =========================

@router.post("/", response_model=schemas.VehicleResponse)
def create_vehicle(
    vehicle: schemas.VehicleCreate,
    db: Session = Depends(get_db)
):
    # Check whether vehicle number already exists
    existing_vehicle = (
        db.query(models.Vehicle)
        .filter(models.Vehicle.vehicle_number == vehicle.vehicle_number)
        .first()
    )

    if existing_vehicle:
        raise HTTPException(
            status_code=400,
            detail="Vehicle number already exists"
        )

    # Check customer exists
    customer = (
        db.query(models.Customer)
        .filter(models.Customer.id == vehicle.customer_id)
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    new_vehicle = models.Vehicle(
        customer_id=vehicle.customer_id,
        vehicle_number=vehicle.vehicle_number,
        vehicle_type=vehicle.vehicle_type,
        model=vehicle.model
    )

    db.add(new_vehicle)
    db.commit()
    db.refresh(new_vehicle)

    return new_vehicle


# =========================
# GET ALL VEHICLES
# =========================

@router.get("/", response_model=list[schemas.VehicleResponse])
def get_vehicles(
    db: Session = Depends(get_db)
):
    vehicles = db.query(models.Vehicle).all()
    return vehicles


# =========================
# GET SINGLE VEHICLE
# =========================

@router.get("/{vehicle_id}", response_model=schemas.VehicleResponse)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    vehicle = (
        db.query(models.Vehicle)
        .filter(models.Vehicle.id == vehicle_id)
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return vehicle


# =========================
# UPDATE VEHICLE
# =========================

@router.put("/{vehicle_id}", response_model=schemas.VehicleResponse)
def update_vehicle(
    vehicle_id: int,
    vehicle_data: schemas.VehicleCreate,
    db: Session = Depends(get_db)
):
    vehicle = (
        db.query(models.Vehicle)
        .filter(models.Vehicle.id == vehicle_id)
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    # Check customer exists
    customer = (
        db.query(models.Customer)
        .filter(models.Customer.id == vehicle_data.customer_id)
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Check duplicate vehicle number
    duplicate = (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.vehicle_number == vehicle_data.vehicle_number,
            models.Vehicle.id != vehicle_id
        )
        .first()
    )

    if duplicate:
        raise HTTPException(
            status_code=400,
            detail="Vehicle number already exists"
        )

    vehicle.customer_id = vehicle_data.customer_id
    vehicle.vehicle_number = vehicle_data.vehicle_number
    vehicle.vehicle_type = vehicle_data.vehicle_type
    vehicle.model = vehicle_data.model

    db.commit()
    db.refresh(vehicle)

    return vehicle


# =========================
# DELETE VEHICLE
# =========================

@router.delete("/{vehicle_id}")
def delete_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    vehicle = (
        db.query(models.Vehicle)
        .filter(models.Vehicle.id == vehicle_id)
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    db.delete(vehicle)
    db.commit()

    return {
        "message": "Vehicle deleted successfully"
    }
