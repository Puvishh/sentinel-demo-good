from fastapi import FastAPI

app = FastAPI(title="Sentinel Demo Service", version="0.1.0")

@app.get("/")
def read_root():
    return {"message": "Sentinel Demo Service is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
