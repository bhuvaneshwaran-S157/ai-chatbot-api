import asyncio
from pydantic import ValidationError, BaseModel
import httpx

async def get_post():

    async with httpx.AsyncClient() as client:
        response = await client.get("https://jsonplaceholder.typicode.com/users/1")
        print(response.status_code)
        data=response.json()
        print(data["name"], data["email"])



async def create_post():

    async with httpx.AsyncClient() as client:
        data = {
            "title": "Learning AI Engineering",
            "body": "Building AI backends with Python",
            "userId": 1
        }

        response=await client.post("https://jsonplaceholder.typicode.com/posts",json=data)

        print(response.status_code)
        print(response.json())


asyncio.run(create_post())
asyncio.run(get_post())