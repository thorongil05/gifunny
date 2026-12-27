import constants
import requests
from .persistence_exception import PersistenceException
from model.gif import Gif
from http.client import OK

REQUEST_TIMEOUT_SECONDS = 10


class GiphyManager:

    def __init__(self) -> None:
        self.search_end_point = 'https://api.giphy.com/v1/gifs/search'
        
        
    def get_search_params(self, query: str, limit: int = 50):
        token = constants.GIPHY_TOKEN
        if not token:
            raise PersistenceException('The provided token is null.')
        return {
            "api_key": token,
            "q": query,
            "limit": limit
        }

    def get_gifs(self, query: str, limit: int = 50) -> list[Gif]:
        try:
            url = self.search_end_point
            search_parameters = self.get_search_params(query, limit=limit)
            request = requests.get(
                url=url,
                params=search_parameters,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            if request.status_code != OK:
                raise PersistenceException(f'GIPHY responded with status {request.status_code}.')
            response = request.json()
            return [
                Gif(
                    name=element['title'],
                    rating=element['rating'],
                    url=element['images']['original']['url'],
                    creator=element['username'],
                )
                for element in response['data']
            ]
        except PersistenceException:
            raise
        except Exception as e:
            # The text of requests' exceptions contains the full URL, API key included:
            # expose only the type, and drop the cause so it never reaches the logs.
            raise PersistenceException(f'Error retrieving the gifs: {type(e).__name__}.') from None