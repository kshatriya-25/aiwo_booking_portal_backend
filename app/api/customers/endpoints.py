# OM VIGHNHARTAYE NAMO NAMAH :
# backend/app/api/customers/endpoints.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ...database.session import getdb
from ...modals.masters import Booking, Customer, CustomerAddress
from ...utils.utils import response_strct, get_current_user
from ...modals.masters import User
import datetime


router = APIRouter()

def generate_booking_id():
    year = datetime.datetime.utcnow().year
    timestamp = int(datetime.datetime.utcnow().timestamp())
    return f"AIWO-{year}-{timestamp}"


@router.get("/by-phone/{phone}", tags=["customers"])
def get_customer_by_phone(
    phone: str,
    db: Session = Depends(getdb),
    
):
    """
    Fetch customer details by phone number.
    Returns basic profile + addresses.
    Does NOT return booking history.
    """

    customer = db.query(Customer).filter(Customer.phone == phone).first()

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    addresses = (
        db.query(CustomerAddress)
        .filter(CustomerAddress.customer_id == customer.id)
        .all()
    )

    return response_strct(
        status_code=status.HTTP_200_OK,
        detail="Customer fetched successfully",
        data={
            "id": customer.id,
            "name": customer.name,
            "phone": customer.phone,
            "email": customer.email,
            "addresses": [
                {
                    "id": addr.id,
                    "pincode": addr.pincode,
                    "address": addr.address,
                    "area_name": addr.area_name,
                    "city_name": addr.city_name
                }
                for addr in addresses
            ]
        }
    )

@router.post("/create", tags=["customers"])
def create_customer(
    payload: dict,
    db: Session = Depends(getdb)
):
    """
    Public endpoint.
    Creates customer and address.
    No authentication required.
    """

    name = payload.get("name")
    phone = payload.get("phone")
    email = payload.get("email")
    address = payload.get("address")
    pincode = payload.get("pincode")
    area_name = payload.get("area_name")
    city_name = payload.get("city_name")

    if not name or not phone or not address or not pincode:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="name, phone, address and pincode are required"
        )

    # Check if customer already exists by phone
    customer = db.query(Customer).filter(Customer.phone == phone).first()

    if not customer:
        customer = Customer(
            name=name,
            phone=phone,
            email=email
        )
        db.add(customer)
        db.commit()
        db.refresh(customer)

    # Create address
    customer_address = CustomerAddress(
        customer_id=customer.id,
        pincode=pincode,
        address=address,
        area_name=area_name,
        city_name=city_name
    )

    db.add(customer_address)
    db.commit()
    db.refresh(customer_address)

    return response_strct(
        status_code=status.HTTP_201_CREATED,
        detail="Customer created successfully",
        data={
            "customer_id": customer.id,
            "address_id": customer_address.id
        }
    )

@router.post("/book", tags=["customers"])
def create_booking(
    payload: dict,
    db: Session = Depends(getdb)
):
    """
    Public booking endpoint.
    Customer must already exist (identified by phone).
    """

    phone = payload.get("phone")
    pincode = payload.get("pincode")
    address = payload.get("address")
    area_name = payload.get("area_name")
    city_name = payload.get("city_name")
    branch_id = payload.get("branch_id")

    scheduled_date = payload.get("scheduled_date")  # YYYY-MM-DD
    slot_id = payload.get("slot_id")
    slot_time = payload.get("slot_time")

    height = payload.get("height")
    weight = payload.get("weight")

    if not phone or not pincode or not address or not scheduled_date or not slot_id or not slot_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required booking fields"
        )

    customer = db.query(Customer).filter(Customer.phone == phone).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    booking = Booking(
        booking_id=generate_booking_id(),
        customer_id=customer.id,

        pincode=pincode,
        address=address,
        area_name=area_name,
        city_name=city_name,
        branch_id=branch_id,

        height=height,
        weight=weight,

        scheduled_date=datetime.datetime.strptime(scheduled_date, "%Y-%m-%d"),
        slot_id=slot_id,
        slot_time=slot_time,

        status="confirmed"
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    return response_strct(
        status_code=status.HTTP_201_CREATED,
        detail="Booking created successfully",
        data={
            "booking_id": booking.booking_id,
            "customer_name": customer.name,
            "phone": customer.phone,
            "email": customer.email,
            "scheduled_date": scheduled_date,
            "slot_time": slot_time,
            "address": address,
            "area_name": area_name,
            "city_name": city_name
        }
    )