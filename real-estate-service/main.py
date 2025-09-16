from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
import redis
import json
from datetime import datetime

from shared_models.database import get_db
from shared_models.models import RealEstateListing, User
from shared_models.schemas import (
    RealEstateListing as RealEstateListingSchema,
    RealEstateListingCreate,
    RealEstateListingUpdate,
    User as UserSchema
)

app = FastAPI(title="Real Estate Service", version="1.0.0")

# Redis connection
redis_client = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

def get_current_user(token: str = None):
    # In a real implementation, this would validate the JWT token
    # For now, we'll return a mock user
    return UserSchema(id=1, username="test_agent", email="test@example.com", 
                     first_name="Test", last_name="Agent", role="real_estate_agent")

@app.post("/listings", response_model=RealEstateListingSchema)
def create_listing(
    listing: RealEstateListingCreate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    db_listing = RealEstateListing(
        **listing.dict(),
        agent_id=current_user.id
    )
    db.add(db_listing)
    db.commit()
    db.refresh(db_listing)
    
    # Invalidate cache
    redis_client.delete("real_estate_listings:*")
    
    return db_listing

@app.get("/listings", response_model=List[RealEstateListingSchema])
def get_listings(
    skip: int = 0,
    limit: int = 100,
    property_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    bedrooms: Optional[int] = None,
    bathrooms: Optional[int] = None,
    db: Session = Depends(get_db)
):
    # Check cache first
    cache_key = f"real_estate_listings:{skip}:{limit}:{property_type}:{min_price}:{max_price}:{city}:{state}:{bedrooms}:{bathrooms}"
    cached_result = redis_client.get(cache_key)
    
    if cached_result:
        return json.loads(cached_result)
    
    query = db.query(RealEstateListing).filter(RealEstateListing.status == "active")
    
    if property_type:
        query = query.filter(RealEstateListing.property_type == property_type)
    if min_price:
        query = query.filter(RealEstateListing.price >= min_price)
    if max_price:
        query = query.filter(RealEstateListing.price <= max_price)
    if city:
        query = query.filter(RealEstateListing.city.ilike(f"%{city}%"))
    if state:
        query = query.filter(RealEstateListing.state.ilike(f"%{state}%"))
    if bedrooms:
        query = query.filter(RealEstateListing.bedrooms >= bedrooms)
    if bathrooms:
        query = query.filter(RealEstateListing.bathrooms >= bathrooms)
    
    listings = query.offset(skip).limit(limit).all()
    
    # Cache the result for 5 minutes
    redis_client.setex(cache_key, 300, json.dumps([listing.__dict__ for listing in listings], default=str))
    
    return listings

@app.get("/listings/{listing_id}", response_model=RealEstateListingSchema)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = db.query(RealEstateListing).filter(RealEstateListing.id == listing_id).first()
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing

@app.put("/listings/{listing_id}", response_model=RealEstateListingSchema)
def update_listing(
    listing_id: int,
    listing_update: RealEstateListingUpdate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    listing = db.query(RealEstateListing).filter(RealEstateListing.id == listing_id).first()
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    if listing.agent_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this listing")
    
    update_data = listing_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(listing, field, value)
    
    db.commit()
    db.refresh(listing)
    
    # Invalidate cache
    redis_client.delete("real_estate_listings:*")
    
    return listing

@app.delete("/listings/{listing_id}")
def delete_listing(
    listing_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    listing = db.query(RealEstateListing).filter(RealEstateListing.id == listing_id).first()
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    if listing.agent_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this listing")
    
    db.delete(listing)
    db.commit()
    
    # Invalidate cache
    redis_client.delete("real_estate_listings:*")
    
    return {"message": "Listing deleted successfully"}

@app.get("/listings/agent/{agent_id}", response_model=List[RealEstateListingSchema])
def get_agent_listings(
    agent_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    listings = db.query(RealEstateListing).filter(
        RealEstateListing.agent_id == agent_id
    ).offset(skip).limit(limit).all()
    return listings

@app.get("/search", response_model=List[RealEstateListingSchema])
def search_listings(
    q: str = Query(..., description="Search query"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(RealEstateListing).filter(
        and_(
            RealEstateListing.status == "active",
            or_(
                RealEstateListing.title.ilike(f"%{q}%"),
                RealEstateListing.description.ilike(f"%{q}%"),
                RealEstateListing.address.ilike(f"%{q}%"),
                RealEstateListing.city.ilike(f"%{q}%")
            )
        )
    )
    
    listings = query.offset(skip).limit(limit).all()
    return listings

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "real-estate-service"}
