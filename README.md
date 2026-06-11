# 🌱 EcoTrack AI — Digital Re-Wilding Platform

EcoTrack AI is a premium, AI-powered carbon footprint tracker and personal sustainability dashboard. Users can calculate their daily activity emissions (commuting, electricity, diet, plastic usage), record historical stewardship logs, earn badges, and consult a **Sustainability Coach powered by the Gemini API** for personalized carbon-reduction action items.

---

## 🎨 Interface Features

*   **Glassmorphism Theme**: Semi-transparent card panels, glowing emerald-green accent states, and responsive timeline trackers.
*   **Emission Calculator Drawer**: Slide-out form logging transport mode, commute distances, electricity consumption, diet profile, and plastic usage level.
*   **AI Coach & Spirit Guide**: Consulting engine that feeds your carbon metrics to Gemini and prints out personalized steps (along with estimated kg CO2 savings) and motivational quotes using a typewriter animation.
*   **My Forest Timeline**: A virtual representation of your ecological footprint. Maintaining low carbon footprint grades grows your timeline node from a *Seedling* to a *Mature Forest*.
*   **Stewardship Ledger**: A visual datatable modal connecting to SQLite to display all historical calculations sorted by date.
*   **Digital Afforestation & Credits**: Interactive panels allowing users to plant virtual trees (simulating instant footprint reduction offsets) and audit green credit transaction logs.

---

## 🏗️ Technical Architecture

```
d:\Carbon\
 ├── index.html                   # High-fidelity dashboard frontend layout
 ├── index.css                    # Premium CSS variables & glassmorphic styling
 ├── app.js                       # Frontend REST client & DOM controller
 ├── forest_spirit.png            # AI Coach avatar illustration
 ├── .gitignore                   # Ignore environment secrets and local DB
 └── backend/                     # FastAPI backend
      ├── .env                    # Credentials configuration variables
      ├── requirements.txt        # Python packages list
      ├── main.py                 # FastAPI application startup entrypoint
      ├── test_backend.py         # Automated calculations validation harness
      ├── models/                 # SQLAlchemy connections, tables, and schemas
      ├── routers/                # Endpoint paths (/calculate, /recommendations, /summary)
      └── services/               # Calc formulas & Gemini API recommendations
```

---

## 🚀 Execution & Setup Guide

### 1. Start the FastAPI Backend

1.  Open a terminal and navigate to the backend directory:
    ```bash
    cd backend
    ```
2.  Install the dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Configure your environment file by creating `.env` in `backend/`:
    ```ini
    DATABASE_URL=sqlite:///./carbon.db
    GEMINI_API_KEY=your_gemini_api_key_here
    HOST=0.0.0.0
    PORT=8000
    ```
    *(Note: If `GEMINI_API_KEY` is not set, the service automatically switches to a high-quality mock recommendations engine for seamless local evaluation).*
4.  Run the application server:
    ```bash
    python main.py
    ```
    *API documentation will be available at [http://localhost:8000/docs](http://localhost:8000/docs).*

### 2. Launch the Frontend

Launch a lightweight local server to serve the assets from the project root:
```bash
# In the workspace root directory (d:\Carbon)
python -m http.server 3000
```
Open your web browser and navigate to: **[http://localhost:3000](http://localhost:3000)**

*(Alternatively, you can open `index.html` directly by double-clicking it in your file explorer).*

---

## 🧪 Running Tests
Verify database connections, grading parameters, and formulas:
```bash
cd backend
python test_backend.py
```
