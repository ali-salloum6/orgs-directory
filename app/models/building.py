"""
Building model for organization directory.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, func
from sqlalchemy.orm import relationship

from app.db.database import Base


class Building(Base):
    """Building model representing physical locations where organizations are housed."""
    
    __tablename__ = "buildings"
    
    id = Column(Integer, primary_key=True, index=True)
    address = Column(String, nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationship to organizations
    organizations = relationship("Organization", back_populates="building")
    
    def __repr__(self):
        return f"<Building(id={self.id}, address='{self.address}')>" 