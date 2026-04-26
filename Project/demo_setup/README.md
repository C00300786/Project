# Demo Setup Scripts

This folder contains scripts to automate the demo deployment process.

## Files

### `setup_demo.ps1` (Main Script)
**Purpose:** Orchestrates the entire demo setup process
- Starts ngrok HTTP tunnel on port 5000
- Retrieves the public ngrok URL via API
- Launches Flask with the correct BASE_URL environment variable
- Displays login credentials and how to access the app

**Usage:**
```powershell
cd demo_setup
.\setup_demo.ps1
```

### `launch_flask.ps1` (Helper Script)
**Purpose:** Helper script that launches Flask with proper environment configuration
- Sets the BASE_URL environment variable to the ngrok URL
- Activates the virtual environment
- Starts the Flask development server

**Called by:** `setup_demo.ps1` automatically (you don't need to run this directly)

## How It Works

1. **setup_demo.ps1** starts running in your main terminal
2. It launches ngrok in a new window (visible terminal)
3. It waits for ngrok to be ready, then queries localhost:4040/api/tunnels for the public URL
4. It calls **launch_flask.ps1** in another visible window, passing the ngrok URL
5. **launch_flask.ps1** sets BASE_URL and starts Flask
6. Both services run in separate, visible windows so you can monitor them

## Requirements

- PowerShell 5.1+
- ngrok installed and in PATH
- Python 3.x with virtual environment (.venv) set up
- Flask and dependencies installed

## Login Credentials

- **Username:** pyro
- **Password:** admin

## Stopping the Demo

Close both the ngrok and Flask windows, or use PowerShell:
```powershell
Stop-Process -ID <pid>
```

## Troubleshooting

- **ngrok window opens but no URL appears:** Wait 5-10 seconds for ngrok to initialize
- **BASE_URL not set in Flask:** Verify launch_flask.ps1 is in the demo_setup folder
- **Port 5000 already in use:** Kill Flask process or ngrok connection and restart
