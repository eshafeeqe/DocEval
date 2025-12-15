from docling.document_converter import DocumentConverter
import time
import os
import shutil
import uuid

# Initialize model once on module load (singleton pattern)
# According to Docling docs, this might download models on first run
converter = DocumentConverter()

def parse_document(file_obj, filename: str) -> dict:
    """
    Parse a PDF document using Docling.

    Args:
        file_obj: File-like object (e.g., from Streamlit uploader)
        filename: Original filename

    Returns:
        dict: Standardized response matching the old HTTP API format
        {
            "parser_id": "docling_v1",
            "processing_time_sec": float,
            "status": "success" | "error",
            "content": {
                "full_markdown": str,
                "tables": [],
                "images": []
            },
            "detail": str  # Only present on error
        }
    """
    start_time = time.time()

    # Create temp directory if it doesn't exist
    temp_dir = "./data/temp"
    os.makedirs(temp_dir, exist_ok=True)

    # Generate unique temp filename to avoid collisions
    unique_id = uuid.uuid4().hex[:8]
    temp_path = os.path.join(temp_dir, f"{unique_id}_{filename}")

    try:
        # Save uploaded file to temp location
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file_obj, f)

        # Run Docling conversion
        result = converter.convert(temp_path)
        markdown_output = result.document.export_to_markdown()

        # Return standardized JSON response
        return {
            "parser_id": "docling_v1",
            "processing_time_sec": time.time() - start_time,
            "status": "success",
            "content": {
                "full_markdown": markdown_output,
                # Placeholder for tables/images logic if needed later
                "tables": [],
                "images": []
            }
        }
    except Exception as e:
        # Return error response in standardized format
        return {
            "status": "error",
            "detail": str(e)
        }
    finally:
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
