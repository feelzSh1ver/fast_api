from fastapi import APIRouter, status
from typing import List

from src.schemas.location import Location, LocationCreate, LocationUpdate
from src.domain.location.use_cases.get_location_by_id import GetLocationByIdUseCase
from src.domain.location.use_cases.get_location import GetLocationsUseCase, GetPublishedLocationsUseCase
from src.domain.location.use_cases.create_location import CreateLocationUseCase
from src.domain.location.use_cases.update_location import UpdateLocationUseCase
from src.domain.location.use_cases.delete_location import DeleteLocationUseCase

router = APIRouter(prefix="/locations", tags=["Locations"])


@router.get("/", response_model=List[Location], status_code=status.HTTP_200_OK)
async def get_locations(skip: int = 0, limit: int = 100):
    use_case = GetLocationsUseCase()
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/published/", response_model=List[Location], status_code=status.HTTP_200_OK)
async def get_published_locations(skip: int = 0, limit: int = 100):
    use_case = GetPublishedLocationsUseCase()
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/{location_id}", response_model=Location, status_code=status.HTTP_200_OK)
async def get_location(location_id: int):
    use_case = GetLocationByIdUseCase()
    return await use_case.execute(location_id=location_id)


@router.post("/", response_model=Location, status_code=status.HTTP_201_CREATED)
async def create_location(location: LocationCreate):
    use_case = CreateLocationUseCase()
    return await use_case.execute(location_data=location)


@router.put("/{location_id}", response_model=Location, status_code=status.HTTP_200_OK)
async def update_location(location_id: int, location: LocationUpdate):
    use_case = UpdateLocationUseCase()
    return await use_case.execute(location_id=location_id, location_data=location)


@router.delete("/{location_id}", status_code=status.HTTP_200_OK)
async def delete_location(location_id: int):
    use_case = DeleteLocationUseCase()
    return await use_case.execute(location_id=location_id)