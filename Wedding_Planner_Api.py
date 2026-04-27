from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List
from fastapi.staticfiles import StaticFiles
import uvicorn

from Agent_Engine import Agent_Executor


app = FastAPI(title = "Aisle & Harmony")

class WeddingRequest(BaseModel):
    relation: str
    source: str
    destination: str
    start_date: str
    end_date: str
    guests: int
    music_genre: str

class WeddingPlanResponse(BaseModel):
    venues: List[str] = []
    music: List[str] = []
    flights: List[str] = []
    error: str = None


app.mount('/static',StaticFiles(directory='static',html=True),name='static',)

@app.get('/')
def app_starting():
    return FileResponse('static/index.html')

@app.post('/plan-wedding',response_model=WeddingPlanResponse)
async def wedding_planner(request: WeddingRequest):
    
    result = await Agent_Executor(
        relation=request.relation,
        source=request.source,
        destination=request.destination,
        start_date=request.start_date,
        end_date=request.end_date,
        guests=request.guests,
        music_genre=request.music_genre
    )
    return result



if __name__ == '__main__':
    uvicorn.run('Wedding_Planner_Api:app',host = '127.0.0.1',port = 8000,reload=True)
