
from fastapi import FastAPI
from app.routers.user import router as users_router
from app.routers.shift import router as shifts_router


app = FastAPI(
    title="Shift Management API",
    description="Employee Shift Management System",
    version="1.0.0"
)

app.include_router(users_router)
app.include_router(shifts_router)

# @app.get("/")
# def home():
#     return {
#         "message": "Shift Management API is running"
#     }
