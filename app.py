from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pdf2docx import Converter
from pathlib import Path
import uuid
import shutil

# Directories
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "output"

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app = FastAPI(title="PDF to DOCX Converter")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


# Home page
@app.get("/", response_class=HTMLResponse)
async def home():
    html_path = BASE_DIR / "templates" / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


# PDF → DOCX conversion route
@app.post("/convert")
async def convert(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        return {"error": "Only PDF files are allowed"}

    # Extract clean name: example.pdf → example
    original_name = Path(file.filename).stem
    output_filename = f"{original_name}.docx"

    # Create temporary paths
    uid = uuid.uuid4().hex
    pdf_path = UPLOAD_DIR / f"input_{uid}.pdf"
    docx_path = OUTPUT_DIR / output_filename

    # Save uploaded PDF
    with open(pdf_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Convert PDF → DOCX
    try:
        cv = Converter(str(pdf_path))
        cv.convert(str(docx_path))
        cv.close()
    except Exception as e:
        return {"error": f"Conversion failed: {str(e)}"}

    return {
        "download_url": f"/download/{output_filename}"
    }



# Download DOCX
@app.get("/download/{filename}")
async def download(filename: str):
    file_path = OUTPUT_DIR / filename
    return FileResponse(file_path, filename=filename)
