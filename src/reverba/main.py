from __future__ import annotations
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import json
from .engine import analyze_room, sample_rooms

BASE=Path(__file__).parent
app=FastAPI(title="Reverba", description="Sabine reverberation home room echo tuning planner")
templates=Jinja2Templates(directory=str(BASE/"templates"))
app.mount("/static", StaticFiles(directory=str(BASE/"static")), name="static")

@app.get("/health")
def health():
    return {"status":"ok","app":"reverba"}

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request, "index.html", {"samples":[r.name for r in sample_rooms()]})

@app.get("/api/sample")
def api_sample():
    return [analyze_room(r) for r in sample_rooms()]

@app.post("/api/analyze")
async def api_analyze(request: Request):
    data = await request.json()
    return JSONResponse(analyze_room(data))

@app.post("/analyze", response_class=HTMLResponse)
def form_analyze(request: Request, name: str=Form("Room"), length_m: float=Form(5), width_m: float=Form(4), height_m: float=Form(2.6), activities: str=Form("calls,dining"), surfaces: str=Form("tile:20,glass:5,bare_wall:35,table:3"), symptoms: str=Form("clap_ring:3,speech_blur:3"), background_noise: str=Form("low"), hard_parallel_walls: bool=Form(False), source_listener_distance_m: float=Form(3.0)):
    def parse_surfaces(text):
        out=[]
        for part in text.split(','):
            if not part.strip(): continue
            if ':' in part:
                mat,area=part.split(':',1)
            else:
                mat,area=part,1
            out.append({"material":mat.strip(),"area_m2":float(area or 0)})
        return out
    def parse_symptoms(text):
        out=[]
        for part in text.split(','):
            if not part.strip(): continue
            if ':' in part:
                typ,sev=part.split(':',1)
            else:
                typ,sev=part,2
            out.append({"symptom_type":typ.strip(),"severity":int(float(sev or 0))})
        return out
    result=analyze_room({"name":name,"length_m":length_m,"width_m":width_m,"height_m":height_m,"activities":[a.strip() for a in activities.split(',') if a.strip()],"surfaces":parse_surfaces(surfaces),"symptoms":parse_symptoms(symptoms),"background_noise":background_noise,"hard_parallel_walls":hard_parallel_walls,"source_listener_distance_m":source_listener_distance_m})
    return templates.TemplateResponse(request, "result.html", {"result":result, "json":json.dumps(result, indent=2)})
