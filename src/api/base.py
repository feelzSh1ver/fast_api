from fastapi import APIRouter, FastAPI, HTTPException
from typing import List
from src.schemas.location import Location, LocationCreate, LocationUpdate

app = FastAPI()

router = APIRouter()

posts_db = {}
categories_db = {}
comments_db = {}
locations_db = {}

@router.get("/locations/", response_model=List[Location])
async def get_locations():
    return list(locations_db.values())

@router.post("/locations/", response_model=Location)
async def create_location(location: LocationCreate):
    new_location = Location(id=len(locations_db) + 1, **location.model_dump())
    locations_db[new_location.id] = new_location
    return new_location

@router.put("/locations/{location_id}", response_model=Location)
async def update_location(location_id: int, location: LocationUpdate):
    if location_id not in locations_db:
        raise HTTPException(status_code=404, detail="Локация не найдена")
    
    existing_location = locations_db[location_id]
    update_data = location.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(existing_location, field, value)
    
    locations_db[location_id] = existing_location
    return existing_location

@router.delete("/locations/{location_id}")
async def delete_location(location_id: int):
    if location_id not in locations_db:
        raise HTTPException(status_code=404, detail="Локация не найдена")
    
    posts_with_location = [p for p in posts_db.values() if p.location and p.location.id == location_id]
    if posts_with_location:
        for post in posts_with_location:
            post.location = None
    
    del locations_db[location_id]
    return {"message": "Локация успешно удалена"}
