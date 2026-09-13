from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime

from database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=True)


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, nullable=False)
    vehicle_number = Column(String(30), unique=True, nullable=False)
    vehicle_type = Column(String(50), nullable=False)
    model = Column(String(100), nullable=True)


class ServiceRecord(Base):
    __tablename__ = "service_records"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, nullable=False)
    service_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    service_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default="Pending")


class ServiceType(Base):
    __tablename__ = "service_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    base_price = Column(Integer, nullable=True)
    duration_minutes = Column(Integer, nullable=True)


class Technician(Base):
    __tablename__ = "technicians"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    specialization = Column(String(100), nullable=True)
    status = Column(String(50), default="Available")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, nullable=False)
    vehicle_id = Column(Integer, nullable=False)
    service_type_id = Column(Integer, nullable=False)
    technician_id = Column(Integer, nullable=True)
    booking_date = Column(DateTime, nullable=False)
    status = Column(String(50), default="Booked")


class JobCard(Base):
    __tablename__ = "job_cards"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, nullable=False)
    technician_id = Column(Integer, nullable=True)
    complaint = Column(Text, nullable=True)
    diagnosis = Column(Text, nullable=True)
    work_done = Column(Text, nullable=True)
    status = Column(String(50), default="Open")
    created_at = Column(DateTime, default=datetime.utcnow)


class Estimate(Base):
    __tablename__ = "estimates"

    id = Column(Integer, primary_key=True, index=True)
    job_card_id = Column(Integer, nullable=False)
    parts_cost = Column(Integer, default=0)
    labor_cost = Column(Integer, default=0)
    total_cost = Column(Integer, nullable=False)
    status = Column(String(50), default="Pending")
    created_at = Column(DateTime, default=datetime.utcnow)