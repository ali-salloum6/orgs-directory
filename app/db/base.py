"""
Import all models here to ensure they are registered with SQLAlchemy.
"""
from app.db.database import Base  # noqa

# Import all models here to register them with SQLAlchemy
from app.models.building import Building  # noqa
from app.models.activity import Activity  # noqa
from app.models.organization import Organization, OrganizationPhone  # noqa 