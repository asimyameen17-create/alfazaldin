import os
import sys
import subprocess
import webbrowser
import time

def run_cmd(args, env=None):
    """Run a system command and print output."""
    result = subprocess.run(args, capture_output=False, text=True, env=env)
    if result.returncode != 0:
        print(f"[-] Command failed: {' '.join(args)}")
        sys.exit(result.returncode)

def main():
    print("[*] Starting Al Fazal Din Full-Stack Site Setup...")
    
    # 1. Determine Virtual Environment Path
    venv_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".venv")
    
    # 2. Create Virtual Environment if not exists
    if not os.path.exists(venv_dir):
        print(f"[*] Creating Python Virtual Environment at {venv_dir}...")
        run_cmd([sys.executable, "-m", "venv", venv_dir])
        print("[+] Virtual Environment created successfully.")
    else:
        print("[*] Virtual Environment already exists.")
        
    # 3. Determine python and pip executables inside the venv
    if os.name == 'nt': # Windows
        python_exe = os.path.join(venv_dir, "Scripts", "python.exe")
        pip_exe = os.path.join(venv_dir, "Scripts", "pip.exe")
        uvicorn_exe = os.path.join(venv_dir, "Scripts", "uvicorn.exe")
    else: # Unix/MacOS
        python_exe = os.path.join(venv_dir, "bin", "python")
        pip_exe = os.path.join(venv_dir, "bin", "pip")
        uvicorn_exe = os.path.join(venv_dir, "bin", "uvicorn")
        
    # 4. Install requirements
    print("[*] Upgrading pip and installing requirements...")
    run_cmd([python_exe, "-m", "pip", "install", "--upgrade", "pip"])
    requirements_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "requirements.txt")
    run_cmd([pip_exe, "install", "-r", requirements_path])
    print("[+] All dependencies installed successfully.")
    
    # 5. Launch FastAPI application server
    print("[*] Launching Al Fazal Din Web Server via Uvicorn...")
    
    # Auto-open browser after a short delay
    # We can start a separate thread or just do a time delay before launching uvicorn.
    # Since uvicorn blocks, we can spawn a small child process or thread to open the browser,
    # or print the URL clearly. Let's do a simple browser open trick.
    try:
        # Start uvicorn as a subprocess to allow browser opening or run directly
        print("[*] Server will run on http://127.0.0.1:8000")
        print("[*] Press Ctrl+C to terminate the server.")
        
        # We can launch the web browser after a tiny sleep (e.g. 1.5 seconds) in a non-blocking way
        import threading
        def open_browser():
            time.sleep(2.0)
            print("[*] Opening Al Fazal Din Web Portal in your default browser...")
            webbrowser.open("http://127.0.0.1:8000")
            
        threading.Thread(target=open_browser, daemon=True).start()
        
        # Run uvicorn
        subprocess.run([python_exe, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000", "--reload"])
    except KeyboardInterrupt:
        print("\n[+] Web server stopped.")

if __name__ == "__main__":
    main()
