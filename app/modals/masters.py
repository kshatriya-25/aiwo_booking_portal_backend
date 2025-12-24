# OM VIGHNHARTAYE NAMO NAMAH :
# backend/app/modals/masters.py

from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Float,
    Text
)
from sqlalchemy.orm import relationship
from ..database.base_class import Base
import datetime


# =========================
# USER (AUTH / STAFF ONLY)
# =========================

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(20))
    username = Column(String(20), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    phone = Column(String(10))
    role = Column(String(20), default="user")


# =========================
# CUSTOMER (NO LOGIN)
# =========================

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(15), nullable=False)
    email = Column(String(255))

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    addresses = relationship("CustomerAddress", back_populates="customer")
    bookings = relationship("Booking", back_populates="customer")


# =========================
# CUSTOMER ADDRESS
# =========================

class CustomerAddress(Base):
    __tablename__ = "customer_addresses"

    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)

    pincode = Column(String(10), nullable=False)
    address = Column(Text, nullable=False)
    area_name = Column(String(100))
    city_name = Column(String(100))

    customer = relationship("Customer", back_populates="addresses")


# =========================
# SERVICEABLE PINCODES
# =========================

class ServiceablePincode(Base):
    __tablename__ = "serviceable_pincodes"

    id = Column(Integer, primary_key=True)
    pincode = Column(String(10), nullable=False)
    area_name = Column(String(100), nullable=False)
    city_name = Column(String(100), nullable=False)
    branch_id = Column(String(20), nullable=False)
    branch_name = Column(String(100))


# =========================
# BOOKING
# =========================

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)
    booking_id = Column(String(50), unique=True, nullable=False)

    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)

    # Address snapshot
    pincode = Column(String(10), nullable=False)
    address = Column(Text, nullable=False)
    area_name = Column(String(100))
    city_name = Column(String(100))
    branch_id = Column(String(20))

    # Health baseline
    height = Column(Float)
    weight = Column(Float)

    # Scheduling
    scheduled_date = Column(DateTime, nullable=False)
    slot_id = Column(Integer, nullable=False)
    slot_time = Column(String(50), nullable=False)

    status = Column(String(50), default="pending")

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    customer = relationship("Customer", back_populates="bookings")
