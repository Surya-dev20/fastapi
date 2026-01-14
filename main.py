from fastapi import FastAPI,Depends,HTTPException
from sqlalchemy import Engine
from schemas import Todo as todoSchema,TodoCreate
from sqlalchemy.orm import Session 
from database import sessionLocal,Base,engine
from models import Todo


Base.metadata.create_all(bind = engine)

app = FastAPI()

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/todos",response_model=todoSchema)
def create(todo: TodoCreate,db: Session=Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

@app.get("/todos", response_model=list[todoSchema])
def readTodos(db:Session=Depends(get_db)):
    return db.query(Todo).all()

@app.get("/todos/{todo_id}",response_model=todoSchema)
def read(todo_id:int , db: Session=Depends(get_db)):
    result = db.query(Todo).filter(Todo.id == todo_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="not found")
  
    return result

@app.put("/todos/{todo_id}",response_model=todoSchema)
def update_todo(todo_id:int, updated:TodoCreate , db:Session = Depends(get_db)):
    result = db.query(Todo).filter(Todo.id == todo_id).first()
    if not result: 
        raise HTTPException(status_code=404, detail="todo not found")
    for key,val in updated.dict().items():
        setattr(result ,key,val)
    db.commit()
    db.refresh(result)
    return result

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id:int, db: Session = Depends(get_db)):
    result = db.query(Todo).filter(Todo.id == todo_id).first()
    if not result:
        raise HTTPException(status_code=404 , detail="not found")
    db.delete(result)
    db.commit()
    return {"message":"deleted"}