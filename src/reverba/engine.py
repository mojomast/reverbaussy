from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

ABSORPTION = {
    "bare_floor": 0.04,
    "wood_floor": 0.09,
    "tile": 0.03,
    "concrete": 0.02,
    "drywall": 0.05,
    "glass": 0.03,
    "rug": 0.35,
    "carpet": 0.45,
    "heavy_curtain": 0.55,
    "light_curtain": 0.22,
    "upholstery": 0.60,
    "bookshelf": 0.35,
    "plants": 0.18,
    "fabric_art": 0.40,
    "acoustic_panel": 0.75,
    "people": 0.45,
    "table": 0.06,
    "bare_wall": 0.04,
}
ACTIVITY_TARGETS = {"calls":0.45,"tutoring":0.45,"dining":0.65,"tv":0.65,"music":0.85,"play":0.75,"studying":0.55}

@dataclass
class SurfaceInventory:
    material: str
    area_m2: float
    location: str = "unspecified"
    notes: str = ""

    @property
    def coefficient(self) -> float:
        return ABSORPTION.get(self.material, 0.12)

    @property
    def absorption_area(self) -> float:
        return max(0.0, self.area_m2) * self.coefficient

@dataclass
class EchoSymptom:
    symptom_type: str
    severity: int = 0
    activity: str = "general"
    position: str = "unknown"

@dataclass
class RoomInput:
    name: str
    length_m: float
    width_m: float
    height_m: float
    activities: list[str] = field(default_factory=list)
    surfaces: list[SurfaceInventory] = field(default_factory=list)
    symptoms: list[EchoSymptom] = field(default_factory=list)
    background_noise: str = "low"
    hard_parallel_walls: bool = False
    source_listener_distance_m: float = 2.5
    rental_constraints: bool = True

    @property
    def volume_m3(self) -> float:
        return max(1.0, self.length_m * self.width_m * self.height_m)

    @property
    def floor_area_m2(self) -> float:
        return max(1.0, self.length_m * self.width_m)

@dataclass
class TreatmentCard:
    intervention_type: str
    target_surface: str
    estimated_leverage: str
    cost_band: str
    reversibility: str
    safety_notes: str
    rationale: str


def estimate_total_absorption(room: RoomInput) -> float:
    base = 0.05 * (2*(room.length_m*room.width_m + room.length_m*room.height_m + room.width_m*room.height_m))
    surfaces = sum(s.absorption_area for s in room.surfaces)
    people_bonus = 0.7 if any(s.material == "people" for s in room.surfaces) else 0.0
    return max(0.5, base + surfaces + people_bonus)


def estimate_rt60(room: RoomInput) -> float:
    return 0.161 * room.volume_m3 / estimate_total_absorption(room)


def target_rt60(room: RoomInput) -> float:
    vals = [ACTIVITY_TARGETS.get(a, 0.65) for a in room.activities] or [0.65]
    return min(vals)


def risk_band(rt60: float, target: float) -> str:
    if rt60 > target * 1.8: return "severe echo risk"
    if rt60 > target * 1.35: return "high echo risk"
    if rt60 > target * 1.05: return "moderate echo risk"
    if rt60 < max(0.25, target * 0.55): return "over-treated / too dead"
    return "balanced for activity"


def symptom_score(room: RoomInput) -> int:
    weights = {"clap_ring":3,"flutter_ping":4,"hollow_call":3,"speech_blur":4,"tv_harshness":2,"instrument_harshness":2,"listener_fatigue":3,"fine_close_bad_far":3}
    return sum(weights.get(s.symptom_type, 1) * max(0, min(5, s.severity)) for s in room.symptoms)


def noise_warning(room: RoomInput) -> str | None:
    severe_noise = room.background_noise in {"high", "hvac", "street", "neighbor", "appliance"}
    echo_symptoms = symptom_score(room)
    if severe_noise and echo_symptoms < 10:
        return "Symptoms point more to background noise or masking than room reverberation; fix source/noise exposure before buying absorption."
    if any(s.symptom_type in {"hearing_accessibility", "device_settings"} for s in room.symptoms):
        return "Room changes may help clarity, but device settings or hearing-accessibility support may be the primary lever."
    return None


def reflection_paths(room: RoomInput) -> list[dict[str, str]]:
    paths=[]
    mats=[s.material for s in room.surfaces]
    if any(m in mats for m in ["bare_floor","wood_floor","tile","concrete"]) and not any(m in mats for m in ["rug","carpet"]):
        paths.append({"surface":"floor bounce","evidence":"hard uncovered floor between source and listener","mitigation":"add/relocate rug in the speech path"})
    if "glass" in mats:
        paths.append({"surface":"window reflection","evidence":"glass has very low absorption and creates early reflections","mitigation":"close or add heavier curtains during calls/dining"})
    if any(m in mats for m in ["table"]):
        paths.append({"surface":"tabletop reflection","evidence":"large hard table near voices or laptop microphone","mitigation":"move microphone closer, add table runner, or shift seating"})
    if room.hard_parallel_walls or any(s.symptom_type == "flutter_ping" for s in room.symptoms):
        paths.append({"surface":"parallel-wall flutter","evidence":"hard facing surfaces with clap/ping symptoms","mitigation":"break symmetry with bookshelf, fabric art, curtain, or irregular furniture"})
    return paths or [{"surface":"distributed room wash","evidence":"large volume or sparse absorption dominates","mitigation":"add broad soft furnishings before gadgets"}]


def rank_treatments(room: RoomInput, rt60: float, target: float) -> list[TreatmentCard]:
    mats=[s.material for s in room.surfaces]
    cards=[]
    if room.source_listener_distance_m > 2.0:
        cards.append(TreatmentCard("placement","source/listener/microphone","very high","free","fully reversible","Avoid trip hazards and keep microphones off unstable surfaces.","Moving closer improves direct-to-reverberant ratio before buying products."))
    if not any(m in mats for m in ["rug","carpet"]) and any(m in mats for m in ["bare_floor","wood_floor","tile","concrete"]):
        cards.append(TreatmentCard("floor softening","floor path","high","$","reversible","Use rug pads; keep walkways safe.","A rug interrupts the strongest early floor reflection and adds absorption area."))
    if "glass" in mats and "heavy_curtain" not in mats:
        cards.append(TreatmentCard("curtain","windows","high","$$","reversible","Do not block heaters, exits, or vents.","Heavy curtains reduce hard window reflections and can be closed only during calls."))
    if room.hard_parallel_walls:
        cards.append(TreatmentCard("diffusion","parallel wall","medium","$-$$","reversible","Use stable shelves; do not overload walls.","Irregular bookshelves or fabric art break flutter echo without making the room dead."))
    if rt60 > target * 1.4:
        cards.append(TreatmentCard("distributed absorption","bare walls/corners","medium","$$","mostly reversible","Avoid adhesive foam on delicate rental surfaces; follow fire safety labels.","Spread soft surfaces around the room rather than over-treating one spot."))
    if not cards:
        cards.append(TreatmentCard("maintain balance","current layout","low","free","fully reversible","No intervention needed unless activity changes.","The room already appears close to the target reverberation range."))
    return cards


def analyze_room(room: RoomInput | dict[str, Any]) -> dict[str, Any]:
    if isinstance(room, dict):
        room = room_from_dict(room)
    rt=estimate_rt60(room); target=target_rt60(room); band=risk_band(rt,target)
    warning=noise_warning(room)
    absorption=estimate_total_absorption(room)
    score=min(100, max(0, int((rt/target)*45 + symptom_score(room) + (15 if room.hard_parallel_walls else 0))))
    return {
        "room": room.name,
        "volume_m3": round(room.volume_m3, 1),
        "total_absorption_m2_sabins": round(absorption, 1),
        "estimated_rt60_seconds": round(rt, 2),
        "target_rt60_seconds": round(target, 2),
        "risk_band": band,
        "echo_score": score,
        "not_echo_warning": warning,
        "reflection_paths": reflection_paths(room),
        "treatment_cards": [c.__dict__ for c in rank_treatments(room, rt, target)],
        "over_treatment_warning": "Room may feel acoustically dead; preserve some reflective life for music/social comfort." if band.startswith("over") else None,
    }


def room_from_dict(data: dict[str, Any]) -> RoomInput:
    surfaces=[SurfaceInventory(str(s.get("material","drywall")), float(s.get("area_m2",0) or 0), str(s.get("location","")), str(s.get("notes",""))) for s in data.get("surfaces", [])]
    symptoms=[EchoSymptom(str(s.get("symptom_type","speech_blur")), int(s.get("severity",0) or 0), str(s.get("activity","general")), str(s.get("position",""))) for s in data.get("symptoms", [])]
    return RoomInput(
        name=str(data.get("name","Room")), length_m=float(data.get("length_m",4) or 4), width_m=float(data.get("width_m",3) or 3), height_m=float(data.get("height_m",2.5) or 2.5),
        activities=list(data.get("activities", ["calls"])), surfaces=surfaces, symptoms=symptoms,
        background_noise=str(data.get("background_noise","low")), hard_parallel_walls=bool(data.get("hard_parallel_walls", False)), source_listener_distance_m=float(data.get("source_listener_distance_m",2.5) or 2.5), rental_constraints=bool(data.get("rental_constraints", True))
    )


def sample_rooms() -> list[RoomInput]:
    return [
        RoomInput("Bare kitchen",6,4,2.7,["dining","calls"],[SurfaceInventory("tile",24,"floor"),SurfaceInventory("glass",5,"window"),SurfaceInventory("bare_wall",35,"walls"),SurfaceInventory("table",3,"center")],[EchoSymptom("clap_ring",4),EchoSymptom("speech_blur",4)],"low",True,4.0),
        RoomInput("Carpeted bedroom",4,3.2,2.5,["calls","studying"],[SurfaceInventory("carpet",12.8,"floor"),SurfaceInventory("heavy_curtain",4,"window"),SurfaceInventory("upholstery",3,"chair"),SurfaceInventory("bookshelf",4,"wall")],[EchoSymptom("hollow_call",1)],"low",False,1.4),
        RoomInput("Noisy laundry corner",3,2.5,2.4,["calls"],[SurfaceInventory("tile",7.5,"floor"),SurfaceInventory("drywall",20,"walls")],[EchoSymptom("speech_blur",1)],"appliance",False,1.2),
    ]
