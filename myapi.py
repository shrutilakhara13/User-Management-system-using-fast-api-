from fastapi import FastAPI, HTTPException, status, Path, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from typing import Optional
from pydantic import BaseModel

app = FastAPI()

# Mount static files (like CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Set up Jinja2 templates
templates = Jinja2Templates(directory="templates")

# In-memory user store
users = {
    1: {
        "name": "shru",
        "website": "www.shru.com",
        "age": 23,
        "role": "developer"
    }
}

# Base Models
class User(BaseModel):
    name: str
    website: str
    age: int
    role: str

class UpdateUser(BaseModel):
    name: Optional[str] = None
    website: Optional[str] = None
    age: Optional[int] = None
    role: Optional[str] = None


# ---------------- HTML ROUTES ---------------- #

@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "users": users})


@app.post("/add_user", response_class=RedirectResponse)
def add_user(
    user_id: int = Form(...),
    name: str = Form(...),
    website: str = Form(...),
    age: int = Form(...),
    role: str = Form(...)
):
    if user_id in users:
        raise HTTPException(status_code=400, detail="User already exists")
    users[user_id] = {"name": name, "website": website, "age": age, "role": role}
    return RedirectResponse(url="/", status_code=303)


@app.get("/delete/{user_id}", response_class=RedirectResponse)
def delete_user_html(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")
    users.pop(user_id)
    return RedirectResponse(url="/", status_code=303)


# ---------------- API ROUTES ---------------- #

@app.get("/users/{user_id}")
def get_user(user_id: int = Path(..., description="The ID you want to get", gt=0, lt=100)):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User Not Found!")
    return users[user_id]

@app.post("/users/{user_id}", status_code=status.HTTP_201_CREATED)
def create_user(user_id: int, user: User):
    if user_id in users:
        raise HTTPException(status_code=400, detail="User already exists")
    users[user_id] = user.dict()
    return user

@app.put("/users/{user_id}")
def update_user(user_id: int, user: UpdateUser):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User is not here")

    current_user = users[user_id]

    if user.name is not None:
        current_user["name"] = user.name
    if user.website is not None:
        current_user["website"] = user.website
    if user.age is not None:
        current_user["age"] = user.age
    if user.role is not None:
        current_user["role"] = user.role

    return current_user

@app.delete("/users/{user_id}")
def delete_user_api(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User is not here")
    deleted_user = users.pop(user_id)
    return {"message": "User has been deleted", "deleted_user": deleted_user}

@app.get("/users/search/")
def search_by_name(name: Optional[str] = None):
    if not name:
        return {"message": "Name parameter is required"}

    for user in users.values():
        if user["name"] == name:
            return user

    raise HTTPException(status_code=404, detail="User not found!")
