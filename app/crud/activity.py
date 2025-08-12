"""
CRUD operations for Activity model with tree structure support.
"""
from typing import List, Optional, Set
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.activity import Activity
from app.schemas.activity import ActivityCreate, ActivityUpdate


class ActivityCRUD:
    """CRUD operations for Activity model with tree structure support."""
    
    def create(self, db: Session, *, obj_in: ActivityCreate) -> Activity:
        """Create a new activity."""
        # Validate parent relationship and level
        if obj_in.parent_id:
            parent = self.get(db, obj_in.parent_id)
            if not parent:
                raise ValueError(f"Parent activity with ID {obj_in.parent_id} not found")
            if parent.level >= 3:
                raise ValueError("Cannot create child for level 3 activity (max depth is 3)")
            # Set level based on parent level
            level = parent.level + 1
        else:
            level = 1
        
        db_obj = Activity(
            name=obj_in.name,
            parent_id=obj_in.parent_id,
            level=level
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def get(self, db: Session, id: int) -> Optional[Activity]:
        """Get activity by ID."""
        return db.query(Activity).filter(Activity.id == id).first()
    
    def get_multi(
        self, 
        db: Session, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Activity]:
        """Get multiple activities with pagination."""
        return db.query(Activity).offset(skip).limit(limit).all()
    
    def update(
        self, 
        db: Session, 
        *, 
        db_obj: Activity, 
        obj_in: ActivityUpdate
    ) -> Activity:
        """Update an activity."""
        update_data = obj_in.model_dump(exclude_unset=True)
        
        # Handle parent_id change and level recalculation
        if "parent_id" in update_data:
            new_parent_id = update_data["parent_id"]
            if new_parent_id:
                parent = self.get(db, new_parent_id)
                if not parent:
                    raise ValueError(f"Parent activity with ID {new_parent_id} not found")
                if parent.level >= 3:
                    raise ValueError("Cannot set parent to level 3 activity (max depth is 3)")
                # Prevent circular references
                if self._would_create_cycle(db, db_obj.id, new_parent_id):
                    raise ValueError("Cannot set parent - would create circular reference")
                update_data["level"] = parent.level + 1
            else:
                update_data["level"] = 1
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        # Update levels of all descendants if level changed
        if "level" in update_data:
            self._update_descendant_levels(db, db_obj)
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def remove(self, db: Session, *, id: int) -> Activity:
        """Delete an activity and move children to parent."""
        obj = db.query(Activity).get(id)
        if obj:
            # Move children to this activity's parent
            children = db.query(Activity).filter(Activity.parent_id == id).all()
            for child in children:
                child.parent_id = obj.parent_id
                child.level = obj.level if obj.parent_id else 1
                self._update_descendant_levels(db, child)
            
            db.delete(obj)
            db.commit()
        return obj
    
    def get_root_activities(self, db: Session) -> List[Activity]:
        """Get all root level activities (level 1, no parent)."""
        return db.query(Activity).filter(Activity.parent_id.is_(None)).all()
    
    def get_children(self, db: Session, parent_id: int) -> List[Activity]:
        """Get direct children of an activity."""
        return db.query(Activity).filter(Activity.parent_id == parent_id).all()
    
    def get_descendants(self, db: Session, activity_id: int) -> List[Activity]:
        """Get all descendants of an activity (recursive)."""
        descendants = []
        
        def _get_descendants_recursive(parent_id: int):
            children = self.get_children(db, parent_id)
            for child in children:
                descendants.append(child)
                _get_descendants_recursive(child.id)
        
        _get_descendants_recursive(activity_id)
        return descendants
    
    def get_activity_tree(self, db: Session) -> List[Activity]:
        """Get complete activity tree structure."""
        # Get all activities
        all_activities = db.query(Activity).all()
        
        # Build a map for quick lookup
        activity_map = {activity.id: activity for activity in all_activities}
        
        # Populate children for each activity
        for activity in all_activities:
            activity.children = []
        
        # Build parent-child relationships
        root_activities = []
        for activity in all_activities:
            if activity.parent_id:
                parent = activity_map.get(activity.parent_id)
                if parent:
                    parent.children.append(activity)
            else:
                root_activities.append(activity)
        
        # Sort children by name for consistent ordering
        def sort_children_recursive(activities):
            for activity in activities:
                if hasattr(activity, 'children') and activity.children:
                    activity.children.sort(key=lambda x: x.name)
                    sort_children_recursive(activity.children)
        
        sort_children_recursive(root_activities)
        root_activities.sort(key=lambda x: x.name)
        
        return root_activities

    def get_tree(self, db: Session) -> List[Activity]:
        """Alias for get_activity_tree method to match test expectations."""
        return self.get_activity_tree(db)
    
    def search_by_name(
        self, 
        db: Session, 
        *, 
        name_query: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Activity]:
        """Search activities by name (partial match)."""
        return (
            db.query(Activity)
            .filter(Activity.name.ilike(f"%{name_query}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_level(
        self, 
        db: Session, 
        *, 
        level: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Activity]:
        """Get activities by level."""
        return (
            db.query(Activity)
            .filter(Activity.level == level)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_activity_with_descendants_ids(self, db: Session, activity_id: int) -> Set[int]:
        """Get activity ID and all its descendant IDs as a set."""
        activity_ids = {activity_id}
        descendants = self.get_descendants(db, activity_id)
        activity_ids.update(desc.id for desc in descendants)
        return activity_ids
    
    def get_activities_for_hierarchical_search(
        self, 
        db: Session, 
        activity_ids: List[int]
    ) -> Set[int]:
        """
        Get all activity IDs that should be included in a hierarchical search.
        This includes the given activity IDs and all their descendants.
        """
        all_activity_ids = set()
        for activity_id in activity_ids:
            all_activity_ids.update(
                self.get_activity_with_descendants_ids(db, activity_id)
            )
        return all_activity_ids
    
    def _would_create_cycle(self, db: Session, activity_id: int, new_parent_id: int) -> bool:
        """Check if setting new_parent_id as parent would create a cycle."""
        current_id = new_parent_id
        while current_id:
            if current_id == activity_id:
                return True
            parent = self.get(db, current_id)
            current_id = parent.parent_id if parent else None
        return False
    
    def _update_descendant_levels(self, db: Session, activity: Activity):
        """Update levels of all descendants recursively."""
        children = self.get_children(db, activity.id)
        for child in children:
            child.level = activity.level + 1
            db.add(child)
            self._update_descendant_levels(db, child)
    
    def count(self, db: Session) -> int:
        """Count total activities."""
        return db.query(Activity).count()
    
    def count_by_level(self, db: Session, level: int) -> int:
        """Count activities by level."""
        return db.query(Activity).filter(Activity.level == level).count()


# Create instance
activity_crud = ActivityCRUD() 