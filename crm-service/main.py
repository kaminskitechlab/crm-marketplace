from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
import redis
import json
from datetime import datetime, timedelta

from shared_models.database import get_db
from shared_models.models import Customer, Lead, User
from shared_models.schemas import (
    Customer as CustomerSchema,
    CustomerCreate,
    CustomerUpdate,
    Lead as LeadSchema,
    LeadCreate,
    LeadUpdate,
    User as UserSchema
)

app = FastAPI(title="CRM Service", version="1.0.0")

# Redis connection
redis_client = redis.Redis(host='redis', port=6379, db=2, decode_responses=True)

def get_current_user(token: str = None):
    # In a real implementation, this would validate the JWT token
    return UserSchema(id=1, username="test_agent", email="test@example.com", 
                     first_name="Test", last_name="Agent", role="real_estate_agent")

# Customer Management
@app.post("/customers", response_model=CustomerSchema)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    # Check if customer with email already exists
    if customer.email:
        existing_customer = db.query(Customer).filter(
            and_(
                Customer.email == customer.email,
                Customer.agent_id == current_user.id
            )
        ).first()
        if existing_customer:
            raise HTTPException(status_code=400, detail="Customer with this email already exists")
    
    db_customer = Customer(
        **customer.dict(),
        agent_id=current_user.id
    )
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    
    # Invalidate cache
    redis_client.delete(f"customers:{current_user.id}:*")
    
    return db_customer

@app.get("/customers", response_model=List[CustomerSchema])
def get_customers(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    query = db.query(Customer).filter(Customer.agent_id == current_user.id)
    
    if search:
        query = query.filter(
            or_(
                Customer.first_name.ilike(f"%{search}%"),
                Customer.last_name.ilike(f"%{search}%"),
                Customer.email.ilike(f"%{search}%"),
                Customer.phone.ilike(f"%{search}%")
            )
        )
    
    customers = query.offset(skip).limit(limit).all()
    return customers

@app.get("/customers/{customer_id}", response_model=CustomerSchema)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    customer = db.query(Customer).filter(
        and_(
            Customer.id == customer_id,
            Customer.agent_id == current_user.id
        )
    ).first()
    
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer

@app.put("/customers/{customer_id}", response_model=CustomerSchema)
def update_customer(
    customer_id: int,
    customer_update: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    customer = db.query(Customer).filter(
        and_(
            Customer.id == customer_id,
            Customer.agent_id == current_user.id
        )
    ).first()
    
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    update_data = customer_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(customer, field, value)
    
    db.commit()
    db.refresh(customer)
    
    # Invalidate cache
    redis_client.delete(f"customers:{current_user.id}:*")
    
    return customer

@app.delete("/customers/{customer_id}")
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    customer = db.query(Customer).filter(
        and_(
            Customer.id == customer_id,
            Customer.agent_id == current_user.id
        )
    ).first()
    
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db.delete(customer)
    db.commit()
    
    # Invalidate cache
    redis_client.delete(f"customers:{current_user.id}:*")
    
    return {"message": "Customer deleted successfully"}

# Lead Management
@app.post("/leads", response_model=LeadSchema)
def create_lead(
    lead: LeadCreate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    # Verify customer exists and belongs to agent
    customer = db.query(Customer).filter(
        and_(
            Customer.id == lead.customer_id,
            Customer.agent_id == current_user.id
        )
    ).first()
    
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db_lead = Lead(
        **lead.dict(),
        agent_id=current_user.id
    )
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)
    
    return db_lead

@app.get("/leads", response_model=List[LeadSchema])
def get_leads(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    query = db.query(Lead).filter(Lead.agent_id == current_user.id)
    
    if status:
        query = query.filter(Lead.status == status)
    if customer_id:
        query = query.filter(Lead.customer_id == customer_id)
    
    leads = query.offset(skip).limit(limit).all()
    return leads

@app.get("/leads/{lead_id}", response_model=LeadSchema)
def get_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    lead = db.query(Lead).filter(
        and_(
            Lead.id == lead_id,
            Lead.agent_id == current_user.id
        )
    ).first()
    
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return lead

@app.put("/leads/{lead_id}", response_model=LeadSchema)
def update_lead(
    lead_id: int,
    lead_update: LeadUpdate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    lead = db.query(Lead).filter(
        and_(
            Lead.id == lead_id,
            Lead.agent_id == current_user.id
        )
    ).first()
    
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    update_data = lead_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lead, field, value)
    
    db.commit()
    db.refresh(lead)
    
    return lead

@app.delete("/leads/{lead_id}")
def delete_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    lead = db.query(Lead).filter(
        and_(
            Lead.id == lead_id,
            Lead.agent_id == current_user.id
        )
    ).first()
    
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    db.delete(lead)
    db.commit()
    
    return {"message": "Lead deleted successfully"}

# Analytics and Reports
@app.get("/analytics/dashboard")
def get_dashboard_analytics(
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    # Customer analytics
    total_customers = db.query(Customer).filter(Customer.agent_id == current_user.id).count()
    
    # Lead analytics
    total_leads = db.query(Lead).filter(Lead.agent_id == current_user.id).count()
    new_leads = db.query(Lead).filter(
        and_(
            Lead.agent_id == current_user.id,
            Lead.status == "new"
        )
    ).count()
    converted_leads = db.query(Lead).filter(
        and_(
            Lead.agent_id == current_user.id,
            Lead.status == "converted"
        )
    ).count()
    
    # Recent activity (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_customers = db.query(Customer).filter(
        and_(
            Customer.agent_id == current_user.id,
            Customer.created_at >= thirty_days_ago
        )
    ).count()
    
    recent_leads = db.query(Lead).filter(
        and_(
            Lead.agent_id == current_user.id,
            Lead.created_at >= thirty_days_ago
        )
    ).count()
    
    return {
        "customers": {
            "total": total_customers,
            "recent": recent_customers
        },
        "leads": {
            "total": total_leads,
            "new": new_leads,
            "converted": converted_leads,
            "recent": recent_leads,
            "conversion_rate": (converted_leads / total_leads * 100) if total_leads > 0 else 0
        }
    }

@app.get("/analytics/leads-by-source")
def get_leads_by_source(
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    leads_by_source = db.query(
        Lead.source,
        func.count(Lead.id).label('count')
    ).filter(
        Lead.agent_id == current_user.id
    ).group_by(Lead.source).all()
    
    return [{"source": source, "count": count} for source, count in leads_by_source]

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "crm-service"}
