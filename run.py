import uvicorn
from main import free_port

if __name__ == "__main__":
    # Ensure port 8000 is free before starting
    free_port(8000)
    # Start the FastAPI dev server
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

