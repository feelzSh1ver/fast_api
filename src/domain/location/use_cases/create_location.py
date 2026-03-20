from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.location_repository import LocationRepository
from src.schemas.location import Location, LocationCreate

class CreateLocationUseCase:
    def __init__(self):
        self._database = database
        self._repo = LocationRepository()

    async def execute(self, location_data: LocationCreate) -> Location:
        try:
            with self._database.session() as session:
                data = location_data.model_dump()
                location = self._repo.create(session, data)
                session.commit()
                return Location.model_validate(location)
        except Exception as e:
            print(f"Ошибка при создании локации: {e}")
            raise