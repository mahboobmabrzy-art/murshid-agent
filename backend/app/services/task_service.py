from sqlalchemy.orm import Session
from app.models.task import Task


class TaskService:
    @staticmethod
    def list_tasks(db: Session):
        return db.query(Task).all()

    @staticmethod
    def create_task(db: Session, task_in):
        data = task_in.model_dump() if hasattr(task_in, "model_dump") else dict(task_in)
        db_task = Task(**data)
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def update_task(db: Session, task_id: int, task_update):
        db_task = db.query(Task).filter(Task.id == task_id).first()
        if not db_task:
            return None
        data = task_update.model_dump(exclude_unset=True) if hasattr(task_update, "model_dump") else dict(task_update)
        for key, value in data.items():
            if hasattr(db_task, key):
                setattr(db_task, key, value)
        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def delete_task(db: Session, task_id: int) -> bool:
        db_task = db.query(Task).filter(Task.id == task_id).first()
        if not db_task:
            return False
        db.delete(db_task)
        db.commit()
        return True
