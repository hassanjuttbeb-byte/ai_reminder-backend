import os
import socket
import subprocess
from app.main import app

def free_port(port: int):
    """
    Checks if the port is in use and kills the process occupying it.
    Excludes the current process and its parent to avoid self-termination.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                # Port is occupied, find PID(s) using netstat
                output = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode()
                pids = set()
                for line in output.strip().split("\n"):
                    parts = line.split()
                    if len(parts) >= 5:
                        pid = parts[-1]
                        if pid.isdigit() and int(pid) > 0:
                            pids.add(int(pid))
                
                my_pid = os.getpid()
                parent_pid = os.getppid() if hasattr(os, "getppid") else None
                
                killed_any = False
                for pid in pids:
                    if pid != my_pid and pid != parent_pid:
                        print(f"[Port Cleanup] Port {port} is occupied. Killing process {pid}...")
                        subprocess.run(f"taskkill /F /PID {pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        killed_any = True
                
                if killed_any:
                    print(f"[Port Cleanup] Successfully freed port {port}.")
    except Exception as e:
        print(f"[Port Cleanup] Note: Could not automatically free port {port}: {e}")

# Automatically free port 8000 if it is occupied by an orphaned process
free_port(8000)

if __name__ == "__main__":
    import uvicorn
    # Start the FastAPI dev server
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
