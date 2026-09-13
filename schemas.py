from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


# =========================
# CUSTOMER
# =========================

class CustomerCreate(BaseModel):
    name: str
    phone: str
    email: Optional[EmailStr] = None


class CustomerResponse(CustomerCreate):
    id: int

    class Config:
        from_attributes = True


# =========================
# VEHICLE
# =========================

class VehicleCreate(BaseModel):
    customer_id: int
    vehicle_number: str
    vehicle_type: str
    model: Optional[str] = None


class VehicleResponse(VehicleCreate):
    id: int

    class Config:
        from_attributes = True


# =========================
# SERVICE RECORD
# =========================

class ServiceRecordCreate(BaseModel):
    vehicle_id: int
    service_type: str
    description: Optional[str] = None
    status: str = "Pending"


class ServiceRecordResponse(ServiceRecordCreate):
    id: int
    service_date: datetime

    class Config:
        from_attributes = True


# =========================
# SERVICE TYPE
# =========================

class ServiceTypeCreate(BaseModel):
    name: str
    description: Optional[str] = None
    base_price: Optional[int] = None
    duration_minutes: Optional[int] = None


class ServiceTypeResponse(ServiceTypeCreate):
    id: int

    class Config:
        from_attributes = True


# =========================
# TECHNICIAN
# =========================

class TechnicianCreate(BaseModel):
    name: str
    phone: str
    specialization: Optional[str] = None
    status: str = "Available"


class TechnicianResponse(TechnicianCreate):
    id: int

    class Config:
        from_attributes = True


# =========================
# BOOKING
# =========================

class BookingCreate(BaseModel):
    customer_id: int
    vehicle_id: int
    service_type_id: int
    technician_id: Optional[int] = None
    booking_date: datetime
    status: str = "Booked"


class BookingResponse(BookingCreate):
    id: int

    class Config:
        from_attributes = True


# =========================
# JOB CARD
# =========================

class JobCardCreate(BaseModel):
    booking_id: int
    technician_id: Optional[int] = None
    complaint: Optional[str] = None
    diagnosis: Optional[str] = None
    work_done: Optional[str] = None
    status: str = "Open"


class JobCardResponse(JobCardCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# =========================
# ESTIMATE
# =========================

class EstimateCreate(BaseModel):
    job_card_id: int
    parts_cost: int = 0
    labor_cost: int = 0
    status: str = "Pending"


class EstimateResponse(EstimateCreate):
    id: int
    total_cost: int
    created_at: datetime

    class Config:
        from_attributes = True