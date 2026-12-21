from itertools import count
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Todo API")
todos = {}          # stored in memory, lost on restart
ids = count(1)

class TodoIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/todos")
def list_todos():
    return list(todos.values())

@app.post("/todos", status_code=201)
def create_todo(item: TodoIn):
    todo = {"id": next(ids), "title": item.title}
    todos[todo["id"]] = todo
    return todo

@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    if todos.pop(todo_id, None) is None:
        raise HTTPException(status_code=404, detail="Todo not found")