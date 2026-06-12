# Smart Civic Reporter

A local demo web app for civic issue reporting with role-based login, day/night mode, and a dashboard for department officers and host/regional officers.

## Features

- Citizen complaint reporting with photo upload
- Automatic GPS capture and satellite location map
- Problem template cards with referral images
- Dynamic light/dark theme toggle
- Temporary login system for citizens, departments, and regional officers
- Role-based dashboard and status updates
- In-memory complaint routing without external API dependencies

## Run locally

1. Open a terminal in `C:\SmartCivic`.
2. Activate the virtual environment:
   - PowerShell: `c:\SmartCivic\.venv\Scripts\Activate.ps1`
   - Command Prompt: `c:\SmartCivic\.venv\Scripts\activate.bat`
3. Install dependencies:
   - `python -m pip install -r requirements.txt`
4. Run the app:
   - `python app.py`
5. Open `http://127.0.0.1:5000` in a browser.

## Temporary login accounts

- Citizen: `citizen1` / `citizen123`
- Citizen: `citizen2` / `user123`
- Department: `road_officer` / `road123`
- Department: `waste_officer` / `waste123`
- Department: `drain_officer` / `drain123`
- Department: `water_officer` / `water123`
- Department: `lighting_officer` / `light123`
- Host admin: `host_admin` / `host123`
- Regional officer: `north_officer` / `north123`
- Regional officer: `south_officer` / `south123`

## Notes

- The app stores complaints in memory, so data is lost when the server restarts.
- Uploaded images are saved to `uploads/`.
- Department users can update complaint status from the dashboard.
- Host and regional officers can see complaints filtered by region.
