
import os
import shutil
import pytesseract

from PIL import Image
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

# Locate Tesseract automatically, with a Windows fallback.
TESSERACT_PATH = (
    os.getenv("TESSERACT_CMD")
    or shutil.which("tesseract")
)

if TESSERACT_PATH:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
else:
    windows_path = Path(
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    if windows_path.exists():
        pytesseract.pytesseract.tesseract_cmd = str(windows_path)

TESSDATA_DIR = BASE_DIR / "tessdata"


def extract_text_from_image(image_path: str) -> dict:
    try:
        image = Image.open(image_path).convert("RGB")

        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng+tam+hin",
            config=f'--tessdata-dir {TESSDATA_DIR}'
        )

        return {
            "success": True,
            "extracted_text": extracted_text.strip(),
            "message": "Text extracted successfully."
        }

    except Exception as error:
        return {
            "success": False,
            "extracted_text": "",
            "message": str(error)
        }
