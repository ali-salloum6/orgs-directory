"""
Organization model for organization directory.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, Table
from sqlalchemy.orm import relationship

from app.db.database import Base


# Association table for many-to-many relationship between organizations and activities
organization_activities = Table(
    "organization_activities",
    Base.metadata,
    Column("organization_id", Integer, ForeignKey("organizations.id"), primary_key=True),
    Column("activity_id", Integer, ForeignKey("activities.id"), primary_key=True),
)


class Organization(Base):
    """Organization model representing companies/entities in the directory."""
    
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationship to building (many-to-one)
    building = relationship("Building", back_populates="organizations")
    
    # Relationship to phone numbers (one-to-many)
    phones = relationship("OrganizationPhone", back_populates="organization", cascade="all, delete-orphan")
    
    # Many-to-many relationship with activities
    activities = relationship(
        "Activity",
        secondary=organization_activities,
        back_populates="organizations"
    )
    
    def __repr__(self):
        return f"<Organization(id={self.id}, name='{self.name}')>"


class OrganizationPhone(Base):
    """Model for storing multiple phone numbers for organizations."""
    
    __tablename__ = "organization_phones"
    
    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    phone_number = Column(String, nullable=False)
    
    # Relationship to organization (many-to-one)
    organization = relationship("Organization", back_populates="phones")
    
    def __repr__(self):
        return f"<OrganizationPhone(id={self.id}, phone='{self.phone_number}')>" 