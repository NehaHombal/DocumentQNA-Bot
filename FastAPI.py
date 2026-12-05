from fastapi import FastAPI

app = FastAPI(telemetry={"logs": False})

@app.get("/")
def home():
    return {"message": "Welcome to FastAPI!"}