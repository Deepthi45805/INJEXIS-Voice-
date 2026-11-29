from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import io
import os

app = FastAPI(title="INJEXIS Restricted Parser", docs_url=None, redoc_url=None)
MAX_BYTES = 8 * 1024 * 1024

class ParseResult(BaseModel):
    text: str

@app.get("/health")
def health():
    return {"status": "ready"}

@app.post("/parse", response_model=ParseResult)
async def parse_file(file: UploadFile = File(...)):
    name = (file.filename or "").lower()
    if not (name.endswith(".pdf") or name.endswith(".txt")):
        raise HTTPException(status_code=415, detail="Only PDF and TXT files are supported.")
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 8 MB limit.")
    if name.endswith(".txt"):
        try:
            text = data.decode("utf-8", errors="replace")
        except Exception:
            raise HTTPException(status_code=400, detail="Could not decode text file.")
        return ParseResult(text=text[:100000])
    try:
        import fitz
        document = fitz.open(stream=data, filetype="pdf")
        if document.page_count > 30:
            raise HTTPException(status_code=413, detail="PDF exceeds 30 pages.")
        text = "\n".join(page.get_text("text") for page in document)
        document.close()
        return ParseResult(text=text[:100000])
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="PDF parsing failed.")
