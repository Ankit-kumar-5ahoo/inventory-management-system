# InventoryManagementSystem
Inventory System that uses gRPC and XML-RPC on the server side and client side.

## PPT to PDF Converter App
A lightweight CLI app was added to convert PowerPoint files (`.ppt`, `.pptx`) to PDF.

### Requirements
Install one of the following on your machine:
- LibreOffice (`soffice` or `libreoffice` on your PATH)
- or `unoconv`

### Usage
```bash
python3 ppt_to_pdf_app.py /path/to/slides.pptx
```

Optional arguments:
```bash
python3 ppt_to_pdf_app.py /path/to/slides.pptx --output-dir ./exports --timeout 180
```

The generated PDF will be stored in the output directory (or beside the source file by default).
