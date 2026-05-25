from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.location_repository import LocationRepository
from src.schemas.location import Location
from src.core.exceptions.database_exceptions import LocationNotFoundError as DBLocationNotFoundError
from src.core.exceptions.domain_exceptions import LocationNotFoundError

class GetLocationByIdUseCase:
    def __init__(self):
        self._database = database
        self._repo = LocationRepository()

    async def execute(self, location_id: int) -> Location:
        try:
            with self._database.session() as session:
                location = self._repo.get_by_id(session, location_id)
                return Location.model_validate(location)
        except DBLocationNotFoundError as e:
            raise LocationNotFoundError(f"id={location_id}") from e