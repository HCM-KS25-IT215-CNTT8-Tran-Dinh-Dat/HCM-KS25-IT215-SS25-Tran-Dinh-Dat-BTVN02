from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, UploadFile, HTTPException

app = FastAPI()

UPLOAD_FOLDER = Path("storage/documents")

# Tự động tạo thư mục
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
}

ALLOWED_TYPES = {
    "lecture",
    "assignment",
    "reference",
}

MAX_FILE_SIZE = 10 * 1024 * 1024


@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):

    # 1. Kiểm tra tên tài liệu
    if title.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Title is required"
        )

    # 2. Chuẩn hóa mã môn học
    course_code = course_code.strip().upper()

    # 3. Kiểm tra loại tài liệu
    if document_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Invalid document type"
        )

    # 4. Lấy tên file gốc
    original_filename = document.filename or ""

    # 5. Lấy extension bằng Path.suffix
    extension = Path(original_filename).suffix.lower()

    # 6. Kiểm tra extension
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="File type is not allowed"
        )

    # 7. Đọc file
    content = await document.read()

    # 8. Kiểm tra file rỗng
    if len(content) == 0:
        raise HTTPException(
            status_code=400,
            detail="File cannot be empty"
        )

    # 9. Kiểm tra kích thước file
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB"
        )

    # 10. Tạo tên file mới duy nhất
    new_filename = f"{uuid4()}{extension}"

    file_path = UPLOAD_FOLDER / new_filename

    # 11. Lưu file
    with open(file_path, "wb") as output_file:
        output_file.write(content)

    return {
        "success": True,
        "data": {
            "title": title.strip(),
            "course_code": course_code,
            "document_type": document_type,
            "description": description,
            "original_filename": original_filename,
            "stored_filename": new_filename,
            "file_path": str(file_path),
        },
    }