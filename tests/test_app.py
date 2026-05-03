from fastapi.testclient import TestClient
from reverba.main import app
client=TestClient(app)

def test_health(): assert client.get('/health').json()['status']=='ok'

def test_index_html():
    r=client.get('/'); assert r.status_code==200 and 'Reverba' in r.text and 'Analyze room echo' in r.text

def test_api_sample():
    data=client.get('/api/sample').json(); assert len(data)==3 and 'risk_band' in data[0]

def test_api_analyze_post():
    r=client.post('/api/analyze', json={'name':'API room','length_m':5,'width_m':4,'height_m':3,'surfaces':[{'material':'tile','area_m2':20}], 'symptoms':[{'symptom_type':'clap_ring','severity':4}], 'activities':['calls']})
    data=r.json(); assert data['room']=='API room' and data['treatment_cards']

def test_form_analyze():
    r=client.post('/analyze', data={'name':'Form room','length_m':'5','width_m':'4','height_m':'3','activities':'calls','surfaces':'tile:20,glass:5','symptoms':'clap_ring:4','background_noise':'low','source_listener_distance_m':'3'})
    assert r.status_code==200 and 'Form room' in r.text and 'Treatment ladder' in r.text
