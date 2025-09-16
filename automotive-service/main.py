from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
import redis
import json
from datetime import datetime

from shared_models.database import get_db
from shared_models.models import AutomotiveListing, User
from shared_models.schemas import (
    AutomotiveListing as AutomotiveListingSchema,
    AutomotiveListingCreate,
    AutomotiveListingUpdate,
    User as UserSchema
)

app = FastAPI(title="Automotive Service", version="1.0.0")

# Redis connection
redis_client = redis.Redis(host='redis', port=6379, db=1, decode_responses=True)

def get_current_user(token: str = None):
    # In a real implementation, this would validate the JWT token
    return UserSchema(id=1, username="test_dealer", email="test@example.com", 
                     first_name="Test", last_name="Dealer", role="automotive_dealer")

@app.post("/listings", response_model=AutomotiveListingSchema)
def create_listing(
    listing: AutomotiveListingCreate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    # Check if VIN already exists
    if listing.vin:
        existing_listing = db.query(AutomotiveListing).filter(AutomotiveListing.vin == listing.vin).first()
        if existing_listing:
            raise HTTPException(status_code=400, detail="Vehicle with this VIN already exists")
    
    db_listing = AutomotiveListing(
        **listing.dict(),
        dealer_id=current_user.id
    )
    db.add(db_listing)
    db.commit()
    db.refresh(db_listing)
    
    # Invalidate cache
    redis_client.delete("automotive_listings:*")
    
    return db_listing

@app.get("/listings", response_model=List[AutomotiveListingSchema])
def get_listings(
    skip: int = 0,
    limit: int = 100,
    vehicle_type: Optional[str] = None,
    make: Optional[str] = None,
    model: Optional[str] = None,
    min_year: Optional[int] = None,
    max_year: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    max_mileage: Optional[int] = None,
    color: Optional[str] = None,
    db: Session = Depends(get_db)
):
    # Check cache first
    cache_key = f"automotive_listings:{skip}:{limit}:{vehicle_type}:{make}:{model}:{min_year}:{max_year}:{min_price}:{max_price}:{max_mileage}:{color}"
    cached_result = redis_client.get(cache_key)
    
    if cached_result:
        return json.loads(cached_result)
    
    query = db.query(AutomotiveListing).filter(AutomotiveListing.status == "active")
    
    if vehicle_type:
        query = query.filter(AutomotiveListing.vehicle_type == vehicle_type)
    if make:
        query = query.filter(AutomotiveListing.make.ilike(f"%{make}%"))
    if model:
        query = query.filter(AutomotiveListing.model.ilike(f"%{model}%"))
    if min_year:
        query = query.filter(AutomotiveListing.year >= min_year)
    if max_year:
        query = query.filter(AutomotiveListing.year <= max_year)
    if min_price:
        query = query.filter(AutomotiveListing.price >= min_price)
    if max_price:
        query = query.filter(AutomotiveListing.price <= max_price)
    if max_mileage:
        query = query.filter(AutomotiveListing.mileage <= max_mileage)
    if color:
        query = query.filter(AutomotiveListing.color.ilike(f"%{color}%"))
    
    listings = query.offset(skip).limit(limit).all()
    
    # Cache the result for 5 minutes
    redis_client.setex(cache_key, 300, json.dumps([listing.__dict__ for listing in listings], default=str))
    
    return listings

@app.get("/listings/{listing_id}", response_model=AutomotiveListingSchema)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = db.query(AutomotiveListing).filter(AutomotiveListing.id == listing_id).first()
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing

@app.put("/listings/{listing_id}", response_model=AutomotiveListingSchema)
def update_listing(
    listing_id: int,
    listing_update: AutomotiveListingUpdate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    listing = db.query(AutomotiveListing).filter(AutomotiveListing.id == listing_id).first()
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    if listing.dealer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this listing")
    
    update_data = listing_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(listing, field, value)
    
    db.commit()
    db.refresh(listing)
    
    # Invalidate cache
    redis_client.delete("automotive_listings:*")
    
    return listing

@app.delete("/listings/{listing_id}")
def delete_listing(
    listing_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    listing = db.query(AutomotiveListing).filter(AutomotiveListing.id == listing_id).first()
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    if listing.dealer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this listing")
    
    db.delete(listing)
    db.commit()
    
    # Invalidate cache
    redis_client.delete("automotive_listings:*")
    
    return {"message": "Listing deleted successfully"}

@app.get("/listings/dealer/{dealer_id}", response_model=List[AutomotiveListingSchema])
def get_dealer_listings(
    dealer_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    listings = db.query(AutomotiveListing).filter(
        AutomotiveListing.dealer_id == dealer_id
    ).offset(skip).limit(limit).all()
    return listings

@app.get("/inventory/summary")
def get_inventory_summary(
    dealer_id: int,
    db: Session = Depends(get_db)
):
    total_listings = db.query(AutomotiveListing).filter(
        AutomotiveListing.dealer_id == dealer_id
    ).count()
    
    active_listings = db.query(AutomotiveListing).filter(
        and_(
            AutomotiveListing.dealer_id == dealer_id,
            AutomotiveListing.status == "active"
        )
    ).count()
    
    pending_listings = db.query(AutomotiveListing).filter(
        and_(
            AutomotiveListing.dealer_id == dealer_id,
            AutomotiveListing.status == "pending"
        )
    ).count()
    
    sold_listings = db.query(AutomotiveListing).filter(
        and_(
            AutomotiveListing.dealer_id == dealer_id,
            AutomotiveListing.status == "sold"
        )
    ).count()
    
    return {
        "total_listings": total_listings,
        "active_listings": active_listings,
        "pending_listings": pending_listings,
        "sold_listings": sold_listings
    }

@app.get("/search", response_model=List[AutomotiveListingSchema])
def search_listings(
    q: str = Query(..., description="Search query"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(AutomotiveListing).filter(
        and_(
            AutomotiveListing.status == "active",
            or_(
                AutomotiveListing.title.ilike(f"%{q}%"),
                AutomotiveListing.description.ilike(f"%{q}%"),
                AutomotiveListing.make.ilike(f"%{q}%"),
                AutomotiveListing.model.ilike(f"%{q}%")
            )
        )
    )
    
    listings = query.offset(skip).limit(limit).all()
    return listings

@app.get("/makes")
def get_makes(db: Session = Depends(get_db)):
    makes = db.query(AutomotiveListing.make).distinct().all()
    return [make[0] for make in makes if make[0]]

@app.get("/models/{make}")
def get_models(make: str, db: Session = Depends(get_db)):
    models = db.query(AutomotiveListing.model).filter(
        AutomotiveListing.make.ilike(f"%{make}%")
    ).distinct().all()
    return [model[0] for model in models if model[0]]

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "automotive-service"}
