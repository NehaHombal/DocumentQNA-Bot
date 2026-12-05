from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict

app = FastAPI(telemetry={"logs":False})

class EmployeeDetails(BaseModel):
    model_config = ConfigDict(strict=True)
    id: int
    name: str

class Employee(BaseModel):
    additionalProp1: EmployeeDetails

employees = [
    {"id": 1, "name": "Neha"},
    {"id": 2, "name": "Sanjana"},
    {"id": 3, "name": "Shamitha"}
]

# GET all employees
@app.get("/employees")
def get_employees():
    return employees

# GET employee by ID
@app.get("/employees/{employee_id}")
def get_employee(employee_id: int):
    for emp in employees:
        if emp["id"] == employee_id:
            return emp
    return {"message": "Employee not found"}

# POST - Add employee
@app.post("/employees")
def add_employee(employee: Employee):
    employees.append(employee)
    return employee