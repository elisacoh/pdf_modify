# pdf_modify

A Python tool for detecting and modifying title blocks in engineering drawing PDFs.

## What it does

Engineering drawings typically have a title block in the bottom-right corner containing metadata like designer name, date, file name, and drawing number. This tool:

1. Searches the PDF for known title block keywords (e.g. `DRAWN`, `DATE`, `TITLE`, `DWG NO.`)
2. Converts each page to an image and uses OpenCV's Hough line detection to locate the bounding lines of the title block
3. Annotates the PDF with colored markers and lines to visualize the detected region
4. Saves the modified PDF to a specified output directory

## Project structure

```
main.py              # Core logic: PDF loading, keyword search, line detection, orchestration
helper.py            # Drawing utilities: lines, boxes, and position markers on PDF pages
removal_functions.py # Stubs for content removal (in progress)
public/              # Sample engineering drawing PDFs for testing
```

## Dependencies

- [PyMuPDF](https://pymupdf.readthedocs.io/) (`fitz`) — PDF reading and annotation
- [OpenCV](https://opencv.org/) (`cv2`) — image processing and Hough line detection
- [NumPy](https://numpy.org/) — pixel array manipulation

Install with:

```bash
pip install pymupdf opencv-python numpy
```

## Usage

Update the path constants at the top of `main.py`:

```python
PDF_IN1 = "path/to/your/drawing1.pdf"
PDF_IN2 = "path/to/your/drawing2.pdf"
PDF_OUT = "path/to/output/directory"
```

Then run:

```bash
python main.py
```

The modified PDF will be saved as `modified_<original_filename>.pdf` in the output directory.

## Key functions

| Function | Description |
|---|---|
| `find_keywords_position` | Searches all pages for title block keywords and returns their bounding boxes |
| `detect_box_with_lines` | Uses Hough transforms on the page image to locate the title block boundary |
| `find_x_lines` / `find_y_lines` | Detect horizontal/vertical lines near a given position |
| `find_bound` | Selects the extreme keyword position (leftmost, rightmost, etc.) within a region |
| `draw_detected_lines` | Annotates detected lines onto the PDF page with unique colors |
