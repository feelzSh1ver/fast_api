from typing import List
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.location_repository import LocationRepository
from src.schemas.location import Location

class GetLocationsUseCase:
    def __init__(self):
        self._database = database
        self._repo = LocationRepository()

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Location]:
        try:
            with self._database.session() as session:
                locations = self._repo.get_all(session, skip=skip, limit=limit)
                return [Location.model_validate(l) for l in locations]
        except Exception as e:
            print(f"Ошибка при получении списка локаций: {e}")
            raise

class GetPublishedLocationsUseCase:
    def __init__(self):
        self._database = database
        self._repo = LocationRepository()

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Location]:
        try:
            with self._database.session() as session:
                locations = self._repo.get_published(session, skip=skip, limit=limit)
                return [Location.model_validate(l) for l in locations]
        except Exception as e:
            print(f"Ошибка при получении списка опубликованных локаций: {e}")
            raise