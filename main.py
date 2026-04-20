from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Generic,TypeVar
import csv
import os

CSV_FILE = "storage/hikes.csv"
VALID_DIFFICULTY = {"easy", "moderate", "hard"}

app = FastAPI(root_path="/api/v1")

T = TypeVar("T")

class Hike(BaseModel):
    hike_id: int | None = None
    name: str
    date: str
    difficulty: str
class CreateHike(BaseModel):
    name: str
    date: str
    difficulty: str

class HikeWithTotal(BaseModel):
    total_hikes: int
    hikes : list[Hike]
    
    
class HikeSummary(BaseModel):
    total_hikes: int
    difficulty_counts: dict[str, int]
    hikes : list[Hike]

class Response(BaseModel, Generic[T]):
    data: T

def parse_hike(row):
    return Hike(
        hike_id=int(row["hike_id"]),
        name=row["name"],
        date=row["date"],
        difficulty=row["difficulty"]
    )

@app.get("/")
async def root():
    return {"message": "Welcome to the Hiking Tracker!"}


@app.get("/hikes", response_model=Response[list[Hike]] , status_code=200)
async def read_hikes():
    if not os.path.exists(CSV_FILE):
        raise HTTPException(status_code=404, detail="Hike CSV file not found")
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        hikes = [parse_hike(row) for row in reader]
    return {"data": hikes}  

@app.get("/hikes/{hike_id:int}", response_model=Response[Hike], status_code=200)
async def read_hike(hike_id: int):
    if not os.path.exists(CSV_FILE):
        raise HTTPException(status_code=404, detail="Hike CSV file not found")
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if int(row["hike_id"]) == hike_id:
                return {"data": parse_hike(row)}
    raise HTTPException(status_code=404, detail="Hike not found")


@app.post("/hikes", response_model=Response[Hike], status_code=201)
async def create_hike(hike: CreateHike):
    if hike.difficulty.strip().lower() not in VALID_DIFFICULTY:
        raise HTTPException(status_code=400, detail="Invalid difficulty level")
    if len(hike.date.strip()) != 8 or not hike.date.strip().isdigit():
        raise HTTPException(status_code=400, detail="Invalid date format (YYYYMMDD)")
    file_exists = os.path.exists(CSV_FILE)
    hike_id = 1
    if file_exists:
        with open(CSV_FILE, mode='r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                hike_id = max(hike_id, int(row["hike_id"]) + 1)

    new_hike = Hike(
        hike_id=hike_id, 
        name=hike.name.strip().lower(), 
        date=hike.date.strip(), 
        difficulty=hike.difficulty.strip().lower()
    )
    with open(CSV_FILE, mode='a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=["hike_id", "name", "date", "difficulty"])
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "hike_id": new_hike.hike_id,
            "name": new_hike.name,
            "date": new_hike.date,
            "difficulty": new_hike.difficulty
        })
    return {"data": new_hike}

@app.put("/hikes/{hike_id}", response_model=Response[Hike] , status_code=200)
async def update_hike(hike_id: int, hike: CreateHike):
    difficulty = hike.difficulty.strip().lower()
    if difficulty not in VALID_DIFFICULTY:
        raise HTTPException(status_code=400, detail="Invalid difficulty level")
    if len(hike.date.strip()) != 8 or not hike.date.strip().isdigit():
        raise HTTPException(status_code=400, detail="Invalid date format (YYYYMMDD)")
    if not os.path.exists(CSV_FILE):
        raise HTTPException(status_code=404, detail="Hike CSV file not found")

    hikes = []
    updated = None

    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if int(row["hike_id"]) == hike_id:
                updated = Hike(
                    hike_id=hike_id,
                    name=hike.name.strip().lower(),
                    date=hike.date.strip(),
                    difficulty=difficulty
                )
                hikes.append(updated.model_dump())
            else:
                hikes.append(parse_hike(row).model_dump())

    if not updated:
        raise HTTPException(status_code=404, detail="Hike not found")

    with open(CSV_FILE, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=["hike_id", "name", "date", "difficulty"])
        writer.writeheader()
        writer.writerows(hikes)

    return {"data": updated}

@app.delete("/hikes/{hike_id}", status_code=204)
async def delete_hike(hike_id: int):
    if not os.path.exists(CSV_FILE):
        raise HTTPException(status_code=404, detail="Hike CSV file not found")

    hikes = []
    deleted = False

    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if int(row["hike_id"]) == hike_id:
                deleted = True
            else:
                hikes.append(parse_hike(row).model_dump())

    if not deleted:
        raise HTTPException(status_code=404, detail="Hike not found")

    with open(CSV_FILE, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=["hike_id", "name", "date", "difficulty"])
        writer.writeheader()
        writer.writerows(hikes)

    return

@app.get("/hikes/filter/difficulty/{difficulty}", response_model=Response[HikeWithTotal], status_code=200)
async def filter_hikes_by_difficulty(difficulty: str):
    difficulty = difficulty.strip().lower()
    if difficulty not in VALID_DIFFICULTY:
        raise HTTPException(status_code=400, detail="Invalid difficulty level")
    if not os.path.exists(CSV_FILE):
         raise HTTPException(status_code=404, detail="Hike CSV file not found")
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        hikes = [parse_hike(row) for row in reader if row["difficulty"].strip().lower() == difficulty]
        total_hikes = len(hikes)
    return {"data": HikeWithTotal(total_hikes=total_hikes, hikes=hikes)}

@app.get("/hikes/filter/year/{year}", response_model=Response[HikeWithTotal], status_code=200)
async def filter_hikes_by_year(year: str):
    if len(year.strip()) != 4 or not year.strip().isdigit():
        raise HTTPException(status_code=400, detail="Invalid date format (YYYY)")
    if not os.path.exists(CSV_FILE):
        raise HTTPException(status_code=404, detail="Hike CSV file not found")        
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        hikes = [parse_hike(row) for row in reader if row["date"][:4] == year.strip()]
        total_hikes = len(hikes)
    return {"data": HikeWithTotal(total_hikes=total_hikes, hikes=hikes)}

@app.get("/hikes/summary", response_model=Response[HikeSummary], status_code=200)
async def get_hike_summary():
    if not os.path.exists(CSV_FILE):
        raise HTTPException(status_code=404, detail="Hike CSV file not found")
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        hikes = [parse_hike(row) for row in reader]
    
    total_hikes = len(hikes)
    difficulty_counts = {difficulty: 0 for difficulty in VALID_DIFFICULTY}
    for hike in hikes:
        difficulty = hike.difficulty.strip().lower()
        if difficulty in difficulty_counts:
            difficulty_counts[difficulty] += 1
    hikes = sorted(hikes, key=lambda x: x.date, reverse=True)
    summary = HikeSummary(total_hikes=total_hikes, difficulty_counts=difficulty_counts, hikes=hikes)
    return {"data": summary}

@app.get("/hikes/summary/{year}", response_model=Response[HikeSummary], status_code=200)
async def get_hike_summary_by_year(year: str):
    if len(year.strip()) != 4 or not year.strip().isdigit():
        raise HTTPException(status_code=400, detail="Invalid date format (YYYY)")
    if not os.path.exists(CSV_FILE):
        raise HTTPException(status_code=404, detail="Hike CSV file not found")
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        hikes = [parse_hike(row) for row in reader if row["date"][:4] == year.strip()]
    
    total_hikes = len(hikes)
    difficulty_counts = {difficulty: 0 for difficulty in VALID_DIFFICULTY}
    for hike in hikes:
        difficulty = hike.difficulty.strip().lower()
        if difficulty in difficulty_counts:
            difficulty_counts[difficulty] += 1
    hikes = sorted(hikes, key=lambda x: x.date, reverse=True)
    summary = HikeSummary(total_hikes=total_hikes, difficulty_counts=difficulty_counts, hikes=hikes)
    return {"data": summary}
