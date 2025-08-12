"""
Activity model for organization directory.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship

from app.db.database import Base


class Activity(Base):
    """Activity model representing business activity types in a hierarchical tree structure."""
    
    __tablename__ = "activities"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    parent_id = Column(Integer, ForeignKey("activities.id"), nullable=True, index=True)
    level = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Self-referential relationship for tree structure
    parent = relationship("Activity", remote_side=[id], back_populates="children")
    children = relationship("Activity", back_populates="parent")
    
    # Many-to-many relationship with organizations
    organizations = relationship(
        "Organization",
        secondary="organization_activities",
        back_populates="activities"
    )
    
    # Constraint to limit nesting to 3 levels maximum
    __table_args__ = (
        CheckConstraint("level >= 1 AND level <= 3", name="check_activity_level"),
    )
    
    def __repr__(self):
        return f"<Activity(id={self.id}, name='{self.name}', level={self.level})>" 