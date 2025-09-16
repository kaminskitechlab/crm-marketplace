from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    REAL_ESTATE_AGENT = "real_estate_agent"
    AUTOMOTIVE_DEALER = "automotive_dealer"
    CUSTOMER = "customer"

class PropertyType(str, Enum):
    HOUSE = "house"
    APARTMENT = "apartment"
    CONDO = "condo"
    TOWNHOUSE = "townhouse"
    LAND = "land"
    COMMERCIAL = "commercial"

class VehicleType(str, Enum):
    CAR = "car"
    TRUCK = "truck"
    SUV = "suv"
    MOTORCYCLE = "motorcycle"
    BOAT = "boat"
    RV = "rv"

class ListingStatus(str, Enum):
    ACTIVE = "active"
    PENDING = "pending"
    SOLD = "sold"
    RENTED = "rented"
    INACTIVE = "inactive"

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    role: UserRole

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Real Estate Schemas
class RealEstateListingBase(BaseModel):
    title: str
    description: Optional[str] = None
    property_type: PropertyType
    price: float
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    square_feet: Optional[int] = None
    lot_size: Optional[float] = None
    address: str
    city: str
    state: str
    zip_code: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: ListingStatus = ListingStatus.ACTIVE

class RealEstateListingCreate(RealEstateListingBase):
    pass

class RealEstateListingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    property_type: Optional[PropertyType] = None
    price: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    square_feet: Optional[int] = None
    lot_size: Optional[float] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: Optional[ListingStatus] = None

class RealEstateListing(RealEstateListingBase):
    id: int
    agent_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Automotive Schemas
class AutomotiveListingBase(BaseModel):
    title: str
    description: Optional[str] = None
    vehicle_type: VehicleType
    make: str
    model: str
    year: int
    price: float
    mileage: Optional[int] = None
    color: Optional[str] = None
    vin: Optional[str] = None
    status: ListingStatus = ListingStatus.ACTIVE

class AutomotiveListingCreate(AutomotiveListingBase):
    pass

class AutomotiveListingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    vehicle_type: Optional[VehicleType] = None
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    price: Optional[float] = None
    mileage: Optional[int] = None
    color: Optional[str] = None
    vin: Optional[str] = None
    status: Optional[ListingStatus] = None

class AutomotiveListing(AutomotiveListingBase):
    id: int
    dealer_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Customer Schemas
class CustomerBase(BaseModel):
    first_name: str
    last_name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    notes: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    notes: Optional[str] = None

class Customer(CustomerBase):
    id: int
    agent_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Lead Schemas
class LeadBase(BaseModel):
    customer_id: int
    listing_id: Optional[int] = None
    listing_type: Optional[str] = None
    status: str = "new"
    source: Optional[str] = None
    notes: Optional[str] = None

class LeadCreate(LeadBase):
    pass

class LeadUpdate(BaseModel):
    customer_id: Optional[int] = None
    listing_id: Optional[int] = None
    listing_type: Optional[str] = None
    status: Optional[str] = None
    source: Optional[str] = None
    notes: Optional[str] = None

class Lead(LeadBase):
    id: int
    agent_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str
