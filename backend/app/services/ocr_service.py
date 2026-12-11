
import os
import shutil
import time
import logging
import pytesseract

from PIL import Image
from pathlib import Path

logger = logging.getLogger(__name__)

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
    total_start = time.perf_counter()

    try:
        # Measure image loading
        image_start = time.perf_counter()

        image = Image.open(image_path).convert("RGB")

        image_time = time.perf_counter() - image_start

        # Measure Tesseract OCR processing
        ocr_start = time.perf_counter()

        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng+tam+hin",
            config=f'--tessdata-dir {TESSDATA_DIR}'
        )

        ocr_time = time.perf_counter() - ocr_start

        total_time = time.perf_counter() - total_start

        logger.warning(
            "OCR TIMING | Image loading: %.2fs | "
            "Tesseract processing: %.2fs | "
            "Total OCR time: %.2fs",
            image_time,
            ocr_time,
            total_time
        )

        return {
            "success": True,
            "extracted_text": extracted_text.strip(),
            "message": "Text extracted successfully."
        }

    except Exception as error:
        total_time = time.perf_counter() - total_start

        logger.exception(
            "OCR failed after %.2fs",
            total_time
        )

        return {
            "success": False,
            "extracted_text": "",
            "message": str(error)
        }
