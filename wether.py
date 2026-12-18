import os
import requests

from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer

load_dotenv()

mcp = MCPServer("wether-server")

WETHER_API_KEY = os.getenv("WETHER_API_KEY")

BASE_URL = 'https://api.weatherapi.com/v1/current.json'

@mcp.tool()
def get_wether_data(city:str)->dict:
    """
    Get current wether information for given a city.
    
    Args:
      city: Name of the city.
    Returns:
      Curnet wether information.
    """

    if not WETHER_API_KEY:
        return {
            "error":"Wether API key is missing"
        }

    try:
        params = {
            "key":WETHER_API_KEY,
            'q':city
        }

        response = requests.get(
            BASE_URL,
            params = params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        return {
            "city":data["location"]["name"],
            "country":data["location"]["country"],
            "temperature":data["current"]["temp_c"],
            "condition":data["current"]["condition"]["text"]
        }

    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

    except (KeyError, ValueError) as e:
        return {
            "error": f"Invalid wether API response: {str(e)}"
        }
        

if __name__ == "__main__":
    mcp.run()