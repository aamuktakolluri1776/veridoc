# VeriDoc

An Intelligent Document Verification System Using OCR and Machine Learning for Automated Credential Validation.

This is my 3rd year CSE mini project. VeriDoc will take a scanned certificate, read the details from it, compare them with what the candidate entered, and look for signs of editing.

## Progress

- [x] Sample certificates and image cleanup
- [ ] Reading the text with Tesseract OCR
- [ ] Matching the details and checking the records
- [ ] Tamper detection
- [ ] Web page, login and dashboard

## Image cleanup

A photo or scan is often tilted, grainy, faded or has a shadow. OCR makes mistakes on such images, so we clean them first.

![Before and after](samples/cleaned/19MU1A0148_everything_before_after.jpg)

The cleanup has four steps:

1. **Grayscale** removes the colours, because we only need dark and light.
2. **Denoise** removes small dots and grain.
3. **Deskew** finds how much the page is tilted and makes it straight.
4. **Threshold** turns every pixel into pure black or pure white.

![All the steps](samples/cleaned/19MU1A0148_everything_steps.jpg)

To see how each step works, with the pictures, open [the cleanup notebook](notebooks/image_cleanup.ipynb). It runs in Jupyter Notebook.

## Sample data

All certificates here are made by our own code. Meghavaram University, the students and the numbers are all made up, and each certificate is marked as a sample. No real documents are used.

## How to run

Needs Python 3.10 or newer.

```
pip install -r requirements.txt
python samples/generate_certificates.py    # makes the clean certificates
python samples/make_messy.py               # makes the bad scan versions
python backend/cleanup.py                  # cleans them and saves before/after images
python -m pytest                           # runs the tests
```

To clean one image of your own: `python backend/cleanup.py path/to/image.jpg`

## Folders

| Path | What is in it |
|---|---|
| `samples/records.json` | the correct details for each certificate |
| `samples/clean/` | certificates as printed |
| `samples/messy/` | the same certificates as bad scans |
| `samples/cleaned/` | results of the cleanup |
| `backend/cleanup.py` | the cleanup code |
| `notebooks/image_cleanup.ipynb` | the cleanup explained step by step |
| `tests/` | tests for the cleanup |
