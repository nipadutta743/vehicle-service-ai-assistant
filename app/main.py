from fastapi import (
    FastAPI,
    Depends,
    UploadFile,
    File,
    HTTPException,
    WebSocket,
    WebSocketDisconnect,
    Query
)

from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from database import engine, Base, get_db
import models
import schemas

from app.api.auth import router as auth_router
from app.api.deps import get_current_user
from app.db.models.user import User

from app.core.security import decode_access_token

from app.services.document_loader import save_and_extract
from app.services.rag_service import answer_question, index_document


# =========================================================
# DATABASE
# =========================================================

Base.metadata.create_all(bind=engine)


# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI(
    title="Vehicle Service Assistant",
    description="AI Powered Vehicle Service Centre Knowledge and Booking Assistant",
    version="1.0.0"
)


# =========================================================
# STATIC FILES
# =========================================================

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# =========================================================
# AUTH ROUTER
# =========================================================

app.include_router(auth_router)


# =========================================================
# SYSTEM
# =========================================================

@app.get(
    "/",
    tags=["System"]
)
def home():
    return {
        "message": "Vehicle Service Assistant API is running"
    }


# =========================================================
# CUSTOMER
# =========================================================

@app.post(
    "/customers",
    response_model=schemas.CustomerResponse,
    tags=["Customers"]
)
def create_customer(
    customer: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    new_customer = models.Customer(
        name=customer.name,
        phone=customer.phone,
        email=customer.email
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return new_customer


@app.get(
    "/customers",
    response_model=list[schemas.CustomerResponse],
    tags=["Customers"]
)
def get_customers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return db.query(models.Customer).all()


# =========================================================
# VEHICLE
# =========================================================

@app.post(
    "/vehicles",
    response_model=schemas.VehicleResponse,
    tags=["Vehicles"]
)
def create_vehicle(
    vehicle: schemas.VehicleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # -----------------------------
    # Ownership check
    # -----------------------------

    if current_user.role != "admin":

        if current_user.customer_id is None:
            raise HTTPException(
                status_code=403,
                detail="User is not linked to a customer"
            )

        if vehicle.customer_id != current_user.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only create a vehicle for your own customer account"
            )

    # -----------------------------
    # Customer check
    # -----------------------------

    customer = (
        db.query(models.Customer)
        .filter(
            models.Customer.id == vehicle.customer_id
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # -----------------------------
    # Duplicate vehicle check
    # -----------------------------

    existing_vehicle = (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.vehicle_number == vehicle.vehicle_number
        )
        .first()
    )

    if existing_vehicle:
        raise HTTPException(
            status_code=400,
            detail="Vehicle number already registered"
        )

    # -----------------------------
    # Create vehicle
    # -----------------------------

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


@app.get(
    "/vehicles",
    response_model=list[schemas.VehicleResponse],
    tags=["Vehicles"]
)
def get_vehicles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role == "admin":
        return db.query(models.Vehicle).all()

    if current_user.customer_id is None:
        raise HTTPException(
            status_code=403,
            detail="User is not linked to a customer"
        )

    return (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.customer_id == current_user.customer_id
        )
        .all()
    )


@app.get(
    "/vehicles/{vehicle_id}",
    response_model=schemas.VehicleResponse,
    tags=["Vehicles"]
)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    vehicle = (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.id == vehicle_id
        )
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if current_user.role != "admin":

        if current_user.customer_id != vehicle.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only access your own vehicle"
            )

    return vehicle


@app.put(
    "/vehicles/{vehicle_id}",
    response_model=schemas.VehicleResponse,
    tags=["Vehicles"]
)
def update_vehicle(
    vehicle_id: int,
    vehicle_data: schemas.VehicleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    vehicle = (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.id == vehicle_id
        )
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if current_user.role != "admin":

        if current_user.customer_id != vehicle.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only update your own vehicle"
            )

        if vehicle_data.customer_id != current_user.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You cannot change vehicle ownership"
            )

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
            detail="Vehicle number already registered"
        )

    vehicle.customer_id = vehicle_data.customer_id
    vehicle.vehicle_number = vehicle_data.vehicle_number
    vehicle.vehicle_type = vehicle_data.vehicle_type
    vehicle.model = vehicle_data.model

    db.commit()
    db.refresh(vehicle)

    return vehicle


@app.delete(
    "/vehicles/{vehicle_id}",
    tags=["Vehicles"]
)
def delete_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    vehicle = (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.id == vehicle_id
        )
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if current_user.role != "admin":

        if current_user.customer_id != vehicle.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only delete your own vehicle"
            )

    db.delete(vehicle)
    db.commit()

    return {
        "message": "Vehicle deleted successfully"
    }


# =========================================================
# SERVICE RECORD
# =========================================================

@app.post(
    "/service-records",
    response_model=schemas.ServiceRecordResponse,
    tags=["Service Records"]
)
def create_service_record(
    record: schemas.ServiceRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    vehicle = (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.id == record.vehicle_id
        )
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if current_user.role != "admin":

        if current_user.customer_id != vehicle.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only add service records for your own vehicle"
            )

    new_record = models.ServiceRecord(
        vehicle_id=record.vehicle_id,
        service_type=record.service_type,
        description=record.description,
        status=record.status
    )

    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return new_record


@app.get(
    "/service-records",
    response_model=list[schemas.ServiceRecordResponse],
    tags=["Service Records"]
)
def get_service_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role == "admin":
        return db.query(models.ServiceRecord).all()

    if current_user.customer_id is None:
        raise HTTPException(
            status_code=403,
            detail="User is not linked to a customer"
        )

    return (
        db.query(models.ServiceRecord)
        .join(
            models.Vehicle,
            models.Vehicle.id == models.ServiceRecord.vehicle_id
        )
        .filter(
            models.Vehicle.customer_id == current_user.customer_id
        )
        .all()
    )


# =========================================================
# SERVICE HISTORY
# =========================================================

@app.get(
    "/vehicles/{vehicle_id}/service-history",
    response_model=list[schemas.ServiceRecordResponse],
    tags=["Service History"]
)
def get_service_history(
    vehicle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    vehicle = (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.id == vehicle_id
        )
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if current_user.role != "admin":

        if current_user.customer_id != vehicle.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only view your own vehicle history"
            )

    return (
        db.query(models.ServiceRecord)
        .filter(
            models.ServiceRecord.vehicle_id == vehicle_id
        )
        .all()
    )


# =========================================================
# SERVICE TYPES
# =========================================================

@app.post(
    "/service-types",
    response_model=schemas.ServiceTypeResponse,
    tags=["Service Types"]
)
def create_service_type(
    service_type: schemas.ServiceTypeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    existing = (
        db.query(models.ServiceType)
        .filter(
            models.ServiceType.name == service_type.name
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Service type already exists"
        )

    new_service_type = models.ServiceType(
        name=service_type.name,
        description=service_type.description,
        base_price=service_type.base_price,
        duration_minutes=service_type.duration_minutes
    )

    db.add(new_service_type)
    db.commit()
    db.refresh(new_service_type)

    return new_service_type


@app.get(
    "/service-types",
    response_model=list[schemas.ServiceTypeResponse],
    tags=["Service Types"]
)
def get_service_types(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return db.query(models.ServiceType).all()


# =========================================================
# TECHNICIANS
# =========================================================

@app.post(
    "/technicians",
    response_model=schemas.TechnicianResponse,
    tags=["Technicians"]
)
def create_technician(
    technician: schemas.TechnicianCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    existing = (
        db.query(models.Technician)
        .filter(
            models.Technician.phone == technician.phone
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Technician with this phone already exists"
        )

    new_technician = models.Technician(
        name=technician.name,
        phone=technician.phone,
        specialization=technician.specialization,
        status=technician.status
    )

    db.add(new_technician)
    db.commit()
    db.refresh(new_technician)

    return new_technician


@app.get(
    "/technicians",
    response_model=list[schemas.TechnicianResponse],
    tags=["Technicians"]
)
def get_technicians(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return db.query(models.Technician).all()


# =========================================================
# BOOKINGS
# =========================================================

@app.post(
    "/bookings",
    response_model=schemas.BookingResponse,
    tags=["Bookings"]
)
def create_booking(
    booking: schemas.BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # -----------------------------
    # Customer check
    # -----------------------------

    customer = (
        db.query(models.Customer)
        .filter(
            models.Customer.id == booking.customer_id
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # -----------------------------
    # Ownership
    # -----------------------------

    if current_user.role != "admin":

        if current_user.customer_id != booking.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only create bookings for your own account"
            )

    # -----------------------------
    # Vehicle check
    # -----------------------------

    vehicle = (
        db.query(models.Vehicle)
        .filter(
            models.Vehicle.id == booking.vehicle_id
        )
        .first()
    )

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if vehicle.customer_id != booking.customer_id:
        raise HTTPException(
            status_code=400,
            detail="Vehicle does not belong to this customer"
        )

    # -----------------------------
    # Service type
    # -----------------------------

    service_type = (
        db.query(models.ServiceType)
        .filter(
            models.ServiceType.id == booking.service_type_id
        )
        .first()
    )

    if not service_type:
        raise HTTPException(
            status_code=404,
            detail="Service type not found"
        )

    # -----------------------------
    # Technician
    # -----------------------------

    if booking.technician_id is not None:

        technician = (
            db.query(models.Technician)
            .filter(
                models.Technician.id == booking.technician_id
            )
            .first()
        )

        if not technician:
            raise HTTPException(
                status_code=404,
                detail="Technician not found"
            )

    # -----------------------------
    # Booking conflict
    # -----------------------------

    conflict = (
        db.query(models.Booking)
        .filter(
            models.Booking.technician_id == booking.technician_id,
            models.Booking.booking_date == booking.booking_date,
            models.Booking.status == "Booked"
        )
        .first()
    )

    if conflict and booking.technician_id is not None:
        raise HTTPException(
            status_code=400,
            detail="Technician is already booked at this time"
        )

    # -----------------------------
    # Create booking
    # -----------------------------

    new_booking = models.Booking(
        customer_id=booking.customer_id,
        vehicle_id=booking.vehicle_id,
        service_type_id=booking.service_type_id,
        technician_id=booking.technician_id,
        booking_date=booking.booking_date,
        status=booking.status
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return new_booking


@app.get(
    "/bookings",
    response_model=list[schemas.BookingResponse],
    tags=["Bookings"]
)
def get_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role == "admin":
        return db.query(models.Booking).all()

    if current_user.customer_id is None:
        raise HTTPException(
            status_code=403,
            detail="User is not linked to a customer"
        )

    return (
        db.query(models.Booking)
        .filter(
            models.Booking.customer_id == current_user.customer_id
        )
        .all()
    )


# =========================================================
# JOB CARDS
# =========================================================

@app.post(
    "/job-cards",
    response_model=schemas.JobCardResponse,
    tags=["Job Cards"]
)
def create_job_card(
    job_card: schemas.JobCardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    booking = (
        db.query(models.Booking)
        .filter(
            models.Booking.id == job_card.booking_id
        )
        .first()
    )

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if current_user.role != "admin":

        if current_user.customer_id != booking.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only create job cards for your own booking"
            )

    if job_card.technician_id is not None:

        technician = (
            db.query(models.Technician)
            .filter(
                models.Technician.id == job_card.technician_id
            )
            .first()
        )

        if not technician:
            raise HTTPException(
                status_code=404,
                detail="Technician not found"
            )

    new_job_card = models.JobCard(
        booking_id=job_card.booking_id,
        technician_id=job_card.technician_id,
        complaint=job_card.complaint,
        diagnosis=job_card.diagnosis,
        work_done=job_card.work_done,
        status=job_card.status
    )

    db.add(new_job_card)
    db.commit()
    db.refresh(new_job_card)

    return new_job_card


@app.get(
    "/job-cards",
    response_model=list[schemas.JobCardResponse],
    tags=["Job Cards"]
)
def get_job_cards(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role == "admin":
        return db.query(models.JobCard).all()

    if current_user.customer_id is None:
        raise HTTPException(
            status_code=403,
            detail="User is not linked to a customer"
        )

    return (
        db.query(models.JobCard)
        .join(
            models.Booking,
            models.Booking.id == models.JobCard.booking_id
        )
        .filter(
            models.Booking.customer_id == current_user.customer_id
        )
        .all()
    )


# =========================================================
# ESTIMATES
# =========================================================

@app.post(
    "/estimates",
    response_model=schemas.EstimateResponse,
    tags=["Estimates"]
)
def create_estimate(
    estimate: schemas.EstimateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    job_card = (
        db.query(models.JobCard)
        .filter(
            models.JobCard.id == estimate.job_card_id
        )
        .first()
    )

    if not job_card:
        raise HTTPException(
            status_code=404,
            detail="Job card not found"
        )

    booking = (
        db.query(models.Booking)
        .filter(
            models.Booking.id == job_card.booking_id
        )
        .first()
    )

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if current_user.role != "admin":

        if current_user.customer_id != booking.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only create estimates for your own booking"
            )

    total_cost = estimate.parts_cost + estimate.labor_cost

    new_estimate = models.Estimate(
        job_card_id=estimate.job_card_id,
        parts_cost=estimate.parts_cost,
        labor_cost=estimate.labor_cost,
        total_cost=total_cost,
        status=estimate.status
    )

    db.add(new_estimate)
    db.commit()
    db.refresh(new_estimate)

    return new_estimate


@app.get(
    "/estimates",
    response_model=list[schemas.EstimateResponse],
    tags=["Estimates"]
)
def get_estimates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role == "admin":
        return db.query(models.Estimate).all()

    if current_user.customer_id is None:
        raise HTTPException(
            status_code=403,
            detail="User is not linked to a customer"
        )

    return (
        db.query(models.Estimate)
        .join(
            models.JobCard,
            models.JobCard.id == models.Estimate.job_card_id
        )
        .join(
            models.Booking,
            models.Booking.id == models.JobCard.booking_id
        )
        .filter(
            models.Booking.customer_id == current_user.customer_id
        )
        .all()
    )


# =========================================================
# AI / RAG CHAT
# =========================================================

@app.post(
    "/ask",
    tags=["AI Assistant"]
)
def ask_ai(
    question: str,
    current_user: User = Depends(get_current_user)
):

    if not question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    result = answer_question(question)

    return result


# =========================================================
# DOCUMENT UPLOAD
# =========================================================

@app.post(
    "/documents/upload",
    tags=["Documents"]
)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    allowed_extensions = (
        ".pdf",
        ".docx",
        ".txt",
        ".md",
        ".markdown"
    )

    filename = file.filename or ""

    if not filename.lower().endswith(allowed_extensions):
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX, TXT and Markdown files are allowed"
        )

    try:

        destination, extracted_text = await save_and_extract(file)

        if not extracted_text:
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from the document"
            )

        index_document(
            text=extracted_text,
            source=filename
        )

        return {
            "message": "Document uploaded and indexed successfully",
            "filename": filename
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )


# =========================================================
# SECURE WEBSOCKET CHAT
# =========================================================

@app.websocket(
    "/ws/chat"
)
async def websocket_chat(
    websocket: WebSocket,
    token: str = Query(...)
):

    # =====================================================
    # STEP 1 — CHECK JWT TOKEN
    # =====================================================

    payload = decode_access_token(token)

    if not payload:

        await websocket.close(
            code=1008,
            reason="Invalid or expired token"
        )

        return

    # =====================================================
    # STEP 2 — GET USER ID FROM TOKEN
    # =====================================================

    user_id = payload.get("sub")

    if not user_id:

        await websocket.close(
            code=1008,
            reason="Invalid token"
        )

        return

    # =====================================================
    # STEP 3 — OPEN DATABASE SESSION
    # =====================================================

    db = next(get_db())

    user = None

    try:

        # =================================================
        # STEP 4 — FIND USER
        # =================================================

        user = (
            db.query(User)
            .filter(
                User.id == int(user_id)
            )
            .first()
        )

        if not user:

            await websocket.close(
                code=1008,
                reason="User not found"
            )

            return

        # =================================================
        # STEP 5 — CHECK ACTIVE STATUS
        # =================================================

        if not user.is_active:

            await websocket.close(
                code=1008,
                reason="User account is inactive"
            )

            return

        # =================================================
        # STEP 6 — ACCEPT WEBSOCKET CONNECTION
        # =================================================

        await websocket.accept()

        # =================================================
        # STEP 7 — SEND CONNECTION MESSAGE
        # =================================================

        await websocket.send_json({
            "type": "connection",
            "message": "WebSocket connected successfully",
            "user": user.email,
            "role": user.role
        })

        # =================================================
        # STEP 8 — CHAT LOOP
        # =================================================

        while True:

            question = await websocket.receive_text()

            # ---------------------------------------------
            # Empty question check
            # ---------------------------------------------

            if not question.strip():

                await websocket.send_json({
                    "error": "Question cannot be empty"
                })

                continue

            # ---------------------------------------------
            # RAG ANSWER
            # ---------------------------------------------

            try:

                result = answer_question(
                    question
                )

                await websocket.send_json(
                    result
                )

            except Exception as e:

                await websocket.send_json({
                    "error": str(e)
                })

    except WebSocketDisconnect:

        print(
            f"WebSocket client disconnected: "
            f"{user.email if user else 'unknown'}"
        )

    except Exception as e:

        print(
            f"WebSocket error: {e}"
        )

    finally:

        db.close()


# =========================================================
# END
# =========================================================