from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.location_repository import LocationRepository
from src.schemas.location import Location, LocationUpdate

class UpdateLocationUseCase:
    def __init__(self):
        self._database = database
        self._repo = LocationRepository()

    async def execute(self, location_id: int, location_data: LocationUpdate) -> Location:
        try:
            with self._database.session() as session:
                existing = self._repo.get_by_id(session, location_id)
                if not existing:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Локация с id {location_id} не найдена"
                    )
                
                update_data = location_data.model_dump(exclude_unset=True)
                location = self._repo.update(session, location_id, update_data)  
                session.commit()
                
                location_dict = {
                    'id': location.id,
                    'name': location.name,
                    'created_at': location.created_at,  
                    'is_published': getattr(location, 'is_published', True),  
                }
                
                if hasattr(location, 'description') and location.description is not None:
                    location_dict['description'] = location.description
                if hasattr(location, 'city') and location.city is not None:
                    location_dict['city'] = location.city
                if hasattr(location, 'country') and location.country is not None:
                    location_dict['country'] = location.country
                if hasattr(location, 'latitude') and location.latitude is not None:
                    location_dict['latitude'] = location.latitude
                if hasattr(location, 'longitude') and location.longitude is not None:
                    location_dict['longitude'] = location.longitude
                if hasattr(location, 'updated_at') and location.updated_at is not None:
                    location_dict['updated_at'] = location.updated_at
                
                return Location.model_validate(location_dict)
        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при обновлении локации: {e}")
            raise