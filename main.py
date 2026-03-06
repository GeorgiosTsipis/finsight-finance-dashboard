import os
import uuid
import shutil
from pathlib import Path

from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from parser import parse_csv

# ── App setup ───────────────────────────────────────────────────────────────
app = FastAPI(title="Personal Finance Dashboard")

BASE_DIR  = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


# ── Routes ───────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Upload page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/upload", response_class=HTMLResponse)
async def upload(request: Request, file: UploadFile = File(...)):
    """
    Accept a CSV upload, parse it, and render the dashboard.
    A unique filename avoids collisions if multiple users upload at once.
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")

    # Save upload to a temp file
    temp_path = UPLOAD_DIR / f"{uuid.uuid4().hex}.csv"
    try:
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        data = parse_csv(str(temp_path))

    except ValueError as e:
        # Column mapping failed — show a friendly error on the upload page
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": str(e)},
            status_code=422,
        )
    except Exception as e:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": f"Could not parse file: {e}"},
            status_code=422,
        )
    finally:
        # Always clean up the temp file
        if temp_path.exists():
            temp_path.unlink()

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request":           request,
            "data":              data,
            "filename":          file.filename,
            # Pre-serialise chart data as Python lists for Jinja2 → JS
            "chart_categories":  list(data.category_totals.keys()),
            "chart_amounts":     list(data.category_totals.values()),
            "chart_months":      [m.display_month for m in data.monthly_summaries],
            "chart_monthly_spend": [m.total_spent for m in data.monthly_summaries],
            "chart_balance_dates": [b["date"] for b in data.balance_over_time],
            "chart_balance_vals":  [b["balance"] for b in data.balance_over_time],
        },
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


# ── Dev server ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)