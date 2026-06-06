from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.goal import Goal
from app.schemas.goal import GoalCreate, GoalUpdate

class GoalService:
    @staticmethod
    def get_goal(db: Session, goal_id: int, user_id: int | None = None) -> Optional[Goal]:
        """Fetch a single goal by its database ID."""
        query = db.query(Goal).filter(Goal.id == goal_id)
        if user_id is not None:
            query = query.filter(Goal.user_id == user_id)
        return query.first()

    @staticmethod
    def get_goals(db: Session, user_id: int | None = None, skip: int = 0, limit: int = 100) -> List[Goal]:
        """Fetch a list of goals with pagination."""
        query = db.query(Goal)
        if user_id is not None:
            query = query.filter(Goal.user_id == user_id)
        return query.order_by(Goal.target_date.asc()).offset(skip).limit(limit).all()

    @staticmethod
    def create_goal(db: Session, goal_in: GoalCreate, user_id: int | None = None) -> Goal:
        """Creates a Goal record in the database."""
        db_goal = Goal(
            title=goal_in.title,
            description=goal_in.description,
            target_date=goal_in.target_date,
            is_completed=False,
            user_id=user_id
        )
        db.add(db_goal)
        db.commit()
        db.refresh(db_goal)
        return db_goal

    @staticmethod
    def update_goal(db: Session, goal_id: int, goal_in: GoalUpdate, user_id: int | None = None) -> Optional[Goal]:
        """Updates an existing goal's fields."""
        query = db.query(Goal).filter(Goal.id == goal_id)
        if user_id is not None:
            query = query.filter(Goal.user_id == user_id)
        db_goal = query.first()
        if not db_goal:
            return None

        update_data = goal_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_goal, key, value)
            
        db.commit()
        db.refresh(db_goal)
        return db_goal

    @staticmethod
    def delete_goal(db: Session, goal_id: int, user_id: int | None = None) -> bool:
        """Deletes a goal record."""
        query = db.query(Goal).filter(Goal.id == goal_id)
        if user_id is not None:
            query = query.filter(Goal.user_id == user_id)
        db_goal = query.first()
        if not db_goal:
            return False
        db.delete(db_goal)
        db.commit()
        return True
