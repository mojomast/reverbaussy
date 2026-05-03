import pytest
from reverba.engine import *

def test_volume(): assert RoomInput("x",4,3,2).volume_m3 == 24

def test_surface_absorption_known(): assert SurfaceInventory("rug",10).absorption_area == pytest.approx(3.5)

def test_surface_absorption_unknown_defaults(): assert SurfaceInventory("mystery",10).coefficient == pytest.approx(0.12)

def test_bare_room_high_risk():
    r=sample_rooms()[0]; a=analyze_room(r); assert "echo risk" in a["risk_band"]; assert a["echo_score"] > 50

def test_soft_room_lower_rt60_than_bare():
    bare,soft=sample_rooms()[0], sample_rooms()[1]
    assert estimate_rt60(soft) < estimate_rt60(bare)

def test_noise_warning_for_appliance():
    a=analyze_room(sample_rooms()[2]); assert a["not_echo_warning"] and "background noise" in a["not_echo_warning"]

def test_flutter_path_detected():
    r=RoomInput("p",5,4,3,["calls"],[SurfaceInventory("drywall",30)], [EchoSymptom("flutter_ping",4)], hard_parallel_walls=True)
    paths=reflection_paths(r); assert any("parallel" in p["surface"] for p in paths)

def test_floor_bounce_detected_without_rug():
    r=RoomInput("f",4,4,3,["calls"],[SurfaceInventory("tile",16)], [])
    assert any("floor" in p["surface"] for p in reflection_paths(r))

def test_window_reflection_detected():
    r=RoomInput("w",4,4,3,["calls"],[SurfaceInventory("glass",6)], [])
    assert any("window" in p["surface"] for p in reflection_paths(r))

def test_table_reflection_detected():
    r=RoomInput("t",4,4,3,["calls"],[SurfaceInventory("table",3)], [])
    assert any("table" in p["surface"] for p in reflection_paths(r))

def test_treatment_placement_for_far_distance():
    r=RoomInput("far",4,4,3,["calls"],[SurfaceInventory("tile",16)], [], source_listener_distance_m=4)
    assert rank_treatments(r, estimate_rt60(r), target_rt60(r))[0].intervention_type == "placement"

def test_rug_recommendation():
    r=RoomInput("rug",4,4,3,["calls"],[SurfaceInventory("tile",16)], [], source_listener_distance_m=1)
    cards=rank_treatments(r, estimate_rt60(r), target_rt60(r)); assert any(c.intervention_type=="floor softening" for c in cards)

def test_curtain_recommendation():
    r=RoomInput("cur",4,4,3,["calls"],[SurfaceInventory("glass",6)], [], source_listener_distance_m=1)
    assert any(c.intervention_type=="curtain" for c in rank_treatments(r, estimate_rt60(r), target_rt60(r)))

def test_target_calls_strict(): assert target_rt60(RoomInput("x",4,4,3,["calls","music"],[],[])) == pytest.approx(0.45)

def test_risk_band_over_treated(): assert risk_band(0.1,0.6).startswith("over")

def test_room_from_dict():
    r=room_from_dict({"name":"x","surfaces":[{"material":"rug","area_m2":2}],"symptoms":[{"symptom_type":"clap_ring","severity":2}]})
    assert r.name=="x" and len(r.surfaces)==1 and len(r.symptoms)==1

def test_analyze_dict_shape():
    a=analyze_room({"name":"x","length_m":4,"width_m":4,"height_m":3,"surfaces":[],"symptoms":[]})
    assert {"room","estimated_rt60_seconds","reflection_paths","treatment_cards"} <= set(a)

def test_over_treatment_warning():
    r=RoomInput("dead",3,3,2.4,["music"],[SurfaceInventory("acoustic_panel",100)], [])
    assert analyze_room(r)["over_treatment_warning"]

def test_symptom_score_weighting():
    assert symptom_score(RoomInput("s",3,3,3,[],[],[EchoSymptom("speech_blur",2)])) == 8

def test_sample_rooms_three(): assert len(sample_rooms()) == 3
