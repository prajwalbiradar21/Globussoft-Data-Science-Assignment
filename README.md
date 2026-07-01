# Globussoft Data Science Assignment

A Python-based project covering two tasks — Amazon product scraping and face verification via a FastAPI service.

Project Structure

```text
Globussoft-Data-Science-Assignment/
│
├── Task1/
│   ├── main.py
│   ├── requirements.txt
│   └── amazon_laptops_YYYYMMDD_HHMMSS.csv
│
├── task2/
│   ├── train.py
│   ├── requirements.txt
│   ├── predict.py
│   └── app.py
│
├── sample_images/
│   ├── person1_photo1.jpg     # same person — photo 1
│   ├── person1_photo2.jpg     # same person — photo 2 
│   ├── person2.jpg            # different person A
│   └── person3.jpg            # different person B
│
└── README.md
```

---

# Task 1 - Amazon Laptop Scraper

## Objective
Scrapes laptop listings from amazon.in and saves results to a timestamped CSV file.

## Extracted details 
Title, Image URL, Rating, Price, Result Type (Ad / Organic)

## Run

```bash
cd task1
python amazon_scraper.py
```

### Output: 

```text
amazon_laptops_20260701_113045.csv
``` 

amazon_laptops_YYYYMMDD_HHMMSS.csv saved in the task1/ folder.

The scraper waits 2–5 seconds between page turns to mimic human browsing behaviour.

-----

# Task 2 — Face Authentication (Face Verification)
A FastAPI service that accepts two face images and determines whether they belong to the same person.

Model: ***InsightFace buffalo_l*** — ArcFace pretrained on MS1MV3 (5 million face images). Weights download automatically on first run.

---

How it works:

```text
Image 1
   │
   ▼
Face Detection
   │
Face Embedding
   │
   ├──────────────► Cosine Similarity ◄──────────────┐
   │                                                 │
Face Embedding                                   Face Detection
   ▲                                                 ▲
   │                                                 │
Image 2
```

## Step 1 — Prepare the model

```bash
cd "Task 2"
python train.py
```

---

Step 2 — Test prediction from terminal

```bash
python predict.py ../sample_images/person1_photo1.jpg ../sample_images/person1_photo2.jpg
```

Expected output:

```text
verification_result: same person
similarity_score: 0.7724
bounding_box_image1: [456, 95, 628, 329]
bounding_box_image2: [443, 95, 618, 330]
```

--- 

## Step 3 — Start the API server

```bash
cd "Task 2"
uvicorn app:app --reload
```

Server:

```text
http://127.0.0.1:8000
```

---

## Step 4 — Interactive docs

Open in browser:

```text
http://127.0.0.1:8000/docs
```

Upload two face images and test the endpoint directly from the browser.

---

## Response format:

```json
{
  "verification_result": "same person",
  "similarity_score": 0.7724,
  "bounding_box_image1": [456, 95, 628, 329],
  "bounding_box_image2": [443, 95, 618, 330]
}
```

---

# Notes
The scraper collects 5 pages by default. Change pages=5 in scrape_laptops() to scrape more.

The FutureWarning about estimate printed in the terminal is from InsightFace internally — it does not affect results and can be ignored.