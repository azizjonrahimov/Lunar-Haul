"""The fleet link (Phase 9): how rovers that run different software reach one model.

The model never reads a maker's message. Three steps stand between a rover and the board:

  1. An ADAPTER per message family turns a status message into one neutral record, VehicleStatus, in SI units.
     Three are written here: VDA 5050 (state + factsheet), the MassRobotics AMR Interoperability Standard
     (statusReport + identityReport) and a ROS 2 style record (sensor_msgs/BatteryState + a pose). What a message
     family does not carry (a battery's size in watt-hours, whether a rover may work in the dark) comes from the
     fleet REGISTRY, one entry per vehicle, filled in once when the rover joins. An adapter skips fields it does not
     know (telemetry) and refuses a message it cannot place (no identity, no battery reading, a stale time stamp).
  2. features_from_records() turns neutral records into the model's 24 + 11 numbers. It is the same arithmetic as
     features.py, which reads the simulator; a test holds the two equal on real decisions.
  3. encode_frame() packs those numbers as int16 into one frame of at most 320 bytes with a version, a schema number
     and a checksum. The board's he_decode() (edge_c.py) refuses any frame whose version, schema or checksum is not
     its own, and a refused frame leaves the marketplace's choice standing.

Honest limits. The adapters follow the public field names of those message families as read on 14 December 2026
(research_notes/phase9/R2_fleet_interoperability.md). They were run on messages written by hand to those schemas,
not on a maker's vehicle or broker. No standard for messages between rovers of different makers on the Moon exists
yet (LunaNet's interoperability specification, version 5, leaves surface-to-surface links open), so this layer is
our proposal, not a conformance claim.
"""
from __future__ import annotations

import math
import struct
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import edge as E
from . import features as F
from .edge_c import FRAME_MAGIC, FRAME_VERSION

STALE_S = 60.0            # a status older than this is not used (VDA 5050 asks for a state message at least every 30 s)
AUTONOMY = ("autonomous", "supervised", "teleop")


class Refused(ValueError):
    """A message the link will not use. The decision it was meant for is the marketplace's."""


# ------------------------------------------------------------------ neutral records

@dataclass
class RegistryEntry:
    """What the fleet knows about a vehicle that no status message carries. Filled in once, when the rover joins."""
    vehicle_id: int
    owner: str
    capacity_kg: float
    battery_full_wh: float
    mtbf_h: float                    # mean hours between faults, as its maker states it
    night_ops: bool = False
    autonomy: str = "autonomous"           # how it is driven when it carries cargo: one of AUTONOMY


@dataclass
class VehicleStatus:
    vehicle_id: int
    t_s: float                       # when the status was made, seconds on the fleet's clock
    battery_wh: float
    location: Optional[str] = None   # the place of the road list it stands at, if it says
    x_m: Optional[float] = None
    y_m: Optional[float] = None
    load_kg: float = 0.0
    ready: bool = True               # it can take a job now
    source: str = "native"
    skipped: List[str] = field(default_factory=list)      # fields of the message the adapter did not know


@dataclass
class OfferRecord:
    """One offer the marketplace collected: a vehicle, a bundle of cargo and the plan for carrying it."""
    vehicle_id: int
    bid_usd: float
    plan_h: float                    # planned hours of the whole job
    approach_h: float                # empty drive to the pickup
    energy_wh: float                 # energy the job needs
    to_dark_h: float                 # hours until dark where the vehicle stands (inf if never)
    n_items: int
    mass_kg: float
    n_urgent: int
    oldest_age_h: float
    mean_age_h: float
    n_stops: int
    own_share: float                 # share of the bundle that belongs to the vehicle's owner's customers
    landing_soon: bool               # a landing is due at the pickup pad within 48 h
    route_km_loaded: float
    left_behind: int                 # items left waiting at the pickup after this bundle


@dataclass
class BaseRecord:
    n_waiting: int
    urgent_kg: float
    waiting_kg: float
    n_free: int
    fleet: int
    to_night_h: float
    landings_48h: int
    operators_free: float
    operators: int
    mean_age_h: float
    is_night: bool
    mtbf_mult: float = 1.0           # the scenario's scaling of every maker's mean hours between faults


# ------------------------------------------------------------------ adapters

def _need(d: Dict[str, Any], key: str, what: str):
    if key not in d or d[key] is None:
        raise Refused(f"{what}: no \"{key}\"")
    return d[key]


def _fresh(t_s: float, now_s: Optional[float], what: str) -> None:
    if now_s is not None and not -5.0 <= now_s - t_s <= STALE_S:
        raise Refused(f"{what}: status is {now_s - t_s:.0f} s old (limit {STALE_S:.0f} s)")


def _iso_s(stamp: str) -> float:
    from datetime import datetime, timezone
    return datetime.fromisoformat(str(stamp).replace("Z", "+00:00")).astimezone(timezone.utc).timestamp()


def _skipped(msg: Dict[str, Any], known: Sequence[str]) -> List[str]:
    return sorted(k for k in msg if k not in known)


def from_vda5050(state: Dict[str, Any], reg: RegistryEntry, now_s: Optional[float] = None) -> VehicleStatus:
    """A VDA 5050 `state` message. batteryState.batteryCharge is a percentage; loads[].weight is in kg; agvPosition is
    in metres on the map named by mapId; lastNodeId is the last node of the order's graph it reached."""
    what = f"VDA 5050 state of vehicle {reg.vehicle_id}"
    _need(state, "serialNumber", what)
    bat = _need(state, "batteryState", what)
    pct = float(_need(bat, "batteryCharge", what))
    if not 0.0 <= pct <= 100.0:
        raise Refused(f"{what}: batteryCharge {pct} is not a percentage")
    t = _iso_s(_need(state, "timestamp", what))
    _fresh(t, now_s, what)
    pos = state.get("agvPosition") or {}
    ok = pos.get("positionInitialized", True)
    errors = [e for e in state.get("errors", []) if str(e.get("errorLevel", "")).upper() == "FATAL"]
    mode = str(state.get("operatingMode", "AUTOMATIC")).upper()
    return VehicleStatus(reg.vehicle_id, t, pct / 100.0 * reg.battery_full_wh, location=state.get("lastNodeId") or None,
                         x_m=float(pos["x"]) if ok and "x" in pos else None, y_m=float(pos["y"]) if ok and "y" in pos else None,
                         load_kg=sum(float(l.get("weight", 0.0) or 0.0) for l in state.get("loads", []) or []),
                         ready=not errors and mode in ("AUTOMATIC", "SEMIAUTOMATIC") and not bat.get("charging", False),
                         source="vda5050",
                         skipped=_skipped(state, ("headerId", "timestamp", "version", "manufacturer", "serialNumber", "orderId", "orderUpdateId",
                                                  "lastNodeId", "lastNodeSequenceId", "nodeStates", "edgeStates", "agvPosition", "velocity",
                                                  "loads", "driving", "paused", "newBaseRequest", "distanceSinceLastNode", "actionStates",
                                                  "batteryState", "operatingMode", "errors", "information", "safetyState", "zoneSetId", "maps")))


def from_massrobotics(status: Dict[str, Any], reg: RegistryEntry, now_s: Optional[float] = None) -> VehicleStatus:
    """A MassRobotics AMR Interoperability `statusReport`. batteryPercentage is a percentage; location is in metres."""
    what = f"MassRobotics statusReport of vehicle {reg.vehicle_id}"
    _need(status, "uid", what)
    pct = float(_need(status, "batteryPercentage", what))
    if not 0.0 <= pct <= 100.0:
        raise Refused(f"{what}: batteryPercentage {pct} is not a percentage")
    t = _iso_s(_need(status, "timestamp", what))
    _fresh(t, now_s, what)
    loc = status.get("location") or {}
    state = str(status.get("operationalState", "idle")).lower()
    return VehicleStatus(reg.vehicle_id, t, pct / 100.0 * reg.battery_full_wh, location=None,   # this family reports a position, not a place of the road list
                         x_m=float(loc["x"]) if "x" in loc else None, y_m=float(loc["y"]) if "y" in loc else None,
                         ready=state in ("idle", "navigating", "waiting") and not status.get("errorCodes"), source="massrobotics",
                         skipped=_skipped(status, ("uid", "timestamp", "operationalState", "location", "velocity", "batteryPercentage",
                                                   "remainingRunTime", "loadPercentageStillAvailable", "errorCodes", "destinations", "path")))


def from_ros2(msg: Dict[str, Any], reg: RegistryEntry, now_s: Optional[float] = None) -> VehicleStatus:
    """A ROS 2 style record: {"stamp": seconds, "battery": sensor_msgs/BatteryState fields, "pose": {"x", "y"}}.
    BatteryState.percentage runs from 0 to 1; if it is not a number, charge (Ah) x voltage (V) is used."""
    what = f"ROS 2 status of vehicle {reg.vehicle_id}"
    bat = _need(msg, "battery", what)
    t = float(_need(msg, "stamp", what))
    _fresh(t, now_s, what)
    pct = bat.get("percentage")
    if pct is not None and not (isinstance(pct, float) and math.isnan(pct)):
        if not 0.0 <= float(pct) <= 1.0:
            raise Refused(f"{what}: BatteryState.percentage {pct} is not between 0 and 1")
        wh = float(pct) * reg.battery_full_wh
    elif bat.get("charge") is not None and bat.get("voltage") is not None and not math.isnan(float(bat["charge"])):
        wh = float(bat["charge"]) * float(bat["voltage"])
    else:
        raise Refused(f"{what}: no battery reading")
    pose = msg.get("pose") or {}
    return VehicleStatus(reg.vehicle_id, t, wh, location=msg.get("frame_place"), x_m=pose.get("x"), y_m=pose.get("y"),
                         load_kg=float(msg.get("payload_kg", 0.0)), ready=bool(msg.get("ready", True)), source="ros2",
                         skipped=_skipped(msg, ("stamp", "battery", "pose", "frame_place", "payload_kg", "ready")))


ADAPTERS = {"vda5050": from_vda5050, "massrobotics": from_massrobotics, "ros2": from_ros2}


# ------------------------------------------------------------------ records -> the model's numbers

def _clip(x: float, lo: float, hi: float) -> float:
    return lo if x < lo else hi if x > hi else x


def features_from_records(base: BaseRecord, offers: Sequence[OfferRecord], status: Dict[int, VehicleStatus],
                          registry: Dict[int, RegistryEntry]) -> Tuple[np.ndarray, np.ndarray]:
    """(context (11,), offers (K, 24)): features.py's numbers, from neutral records. offers: lowest bid first."""
    n_cand = len(offers)
    if not 1 <= n_cand <= E.K_MAX:
        raise Refused(f"{n_cand} offers: the model takes 1 to {E.K_MAX}")
    ctx = np.array([
        _clip(base.n_waiting / 40.0, 0, 4), _clip(base.urgent_kg / 5000.0, 0, 4), _clip(base.waiting_kg / 50000.0, 0, 4),
        base.n_free / max(base.fleet, 1), base.fleet / 10.0, _clip(base.to_night_h / 100.0, 0, 7),
        _clip(base.landings_48h / 5.0, 0, 4), _clip(base.operators_free / max(base.operators, 1), 0, 1),
        n_cand / 8.0, _clip(base.mean_age_h / 48.0, 0, 4), 1.0 if base.is_night else 0.0], dtype=np.float64)
    best = offers[0].bid_usd
    rows = []
    for rank, o in enumerate(offers):
        if o.vehicle_id not in registry:
            raise Refused(f"vehicle {o.vehicle_id} is not in the registry")
        if o.vehicle_id not in status:
            raise Refused(f"no status from vehicle {o.vehicle_id}")
        r, s = registry[o.vehicle_id], status[o.vehicle_id]
        if r.autonomy not in AUTONOMY:
            raise Refused(f"vehicle {o.vehicle_id}: autonomy \"{r.autonomy}\"")
        plan_h = o.plan_h if math.isfinite(o.plan_h) else 240.0
        to_dark = o.to_dark_h if math.isfinite(o.to_dark_h) else 700.0
        mtbf = max(r.mtbf_h * base.mtbf_mult, 1e-6)
        rows.append([
            _clip((o.bid_usd - best) / (abs(best) + 1000.0), 0, 10), rank / max(n_cand - 1, 1), _clip(plan_h / 24.0, 0, 10),
            _clip(o.approach_h / 24.0, 0, 10), o.n_items / 10.0, o.mass_kg / max(r.capacity_kg, 1.0), o.n_urgent / o.n_items,
            1.0 if o.n_urgent else 0.0, _clip(o.oldest_age_h / 48.0, 0, 4), _clip(o.mean_age_h / 48.0, 0, 4),
            _clip(o.energy_wh / max(s.battery_wh, 1.0), 0, 4), s.battery_wh / max(r.battery_full_wh, 1.0),
            _clip(to_dark / 100.0, 0, 7), _clip((to_dark - plan_h) / 24.0, -3, 3),
            1.0 if r.night_ops else 0.0, 1.0 if r.autonomy == "teleop" else 0.0, 1.0 if r.autonomy == "supervised" else 0.0,
            o.n_stops / 4.0, r.capacity_kg / 10000.0, _clip(plan_h / mtbf, 0, 4), o.own_share, 1.0 if o.landing_soon else 0.0,
            _clip(o.route_km_loaded / 10.0, 0, 10), _clip(o.left_behind / 10.0, 0, 4)])
    return ctx, np.array(rows, dtype=np.float64)


def records_from_sim(sim, cands, waiting, free):
    """The neutral records of one decision of the simulator: what a fleet manager would hold at that moment. Used by
    the tests (features_from_records on these must equal features.decision_features) and by the worked example."""
    from ..engine import Job
    t = sim.t
    ages = [t - c.t_ready for c in waiting]
    night_now = sim.is_night(t) if sim.illum is None else False
    to_night = (sim.next_night_start(t) - t) if (sim.illum is None and sim.sc.night_fraction > 0) else 700.0
    base = BaseRecord(len(waiting), sum(c.mass_kg for c in waiting if c.priority == 1), sum(c.mass_kg for c in waiting), len(free),
                      len(sim.vehicles), to_night, len(sim.upcoming_landings(48.0)), sim.operators_available(), sim.sc.n_operators,
                      sum(ages) / len(ages) if ages else 0.0, night_now, sim.sc.mtbf_mult)
    registry, status, offers = {}, {}, []
    for bid, v, bundle, route in cands:
        registry[v.id] = RegistryEntry(v.id, v.owner, v.cls.capacity_kg, v.cls.battery_wh, v.cls.mtbf_h, bool(v.cls.night_ops), v.autonomy)
        status[v.id] = VehicleStatus(v.id, t * 3600.0, v.battery_wh, location=v.location)
        plan_h, km, km_empty, e_wh, _ = sim.job_plan(Job([v], list(bundle), list(route)), t)
        origin = bundle[0].origin
        b_ages = [t - c.t_ready for c in bundle]
        ids = {c.id for c in bundle}
        offers.append(OfferRecord(v.id, bid, plan_h, sim.travel_h(v, v.location, origin, False, False, t), e_wh, sim.next_dark(t, v.location) - t,
                                  len(bundle), sum(c.mass_kg for c in bundle), sum(1 for c in bundle if c.priority == 1), max(b_ages),
                                  sum(b_ages) / len(bundle), len(route),
                                  sum(1 for c in bundle if sim.carrier_of.get(c.owner, c.owner) == v.owner) / len(bundle),
                                  any(pad == origin for _, _, pad in sim.upcoming_landings(48.0)), km - km_empty,
                                  sum(1 for c in waiting if c.origin == origin and c.id not in ids)))
    return base, offers, status, registry


# ------------------------------------------------------------------ the frame

def crc16(data: bytes) -> int:
    """CRC-16/CCITT-FALSE (polynomial 0x1021, start 0xFFFF), as he_crc16 in the C file."""
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def encode_frame(ctx: np.ndarray, X: np.ndarray, schema: int) -> bytes:
    """'H' 'E' version K | schema (uint32) | context (int16 x 11) | K offers (int16 x 24 each) | crc16; little-endian."""
    c, x = E.quantise_inputs(ctx), E.quantise_inputs(X)
    if not 1 <= x.shape[0] <= E.K_MAX:
        raise Refused(f"{x.shape[0]} offers: a frame takes 1 to {E.K_MAX}")
    body = bytes(FRAME_MAGIC) + bytes([FRAME_VERSION, x.shape[0]]) + struct.pack("<I", schema)
    body += struct.pack(f"<{c.size}h", *c.tolist()) + struct.pack(f"<{x.size}h", *x.ravel().tolist())
    return body + struct.pack("<H", crc16(body))


def decode_frame(buf: bytes, schema: int, n_offer: int = F.N_OFFER, n_ctx: int = F.N_CONTEXT) -> Tuple[np.ndarray, np.ndarray]:
    """The integer inputs of a frame: (ctx_q (C,), x_q (K, F)). Refuses what the board refuses."""
    if len(buf) < 8:
        raise Refused("frame too short")
    if tuple(buf[:2]) != FRAME_MAGIC:
        raise Refused("not a HaulNet-Edge frame")
    if buf[2] != FRAME_VERSION:
        raise Refused(f"frame version {buf[2]}, this build reads {FRAME_VERSION}")
    k = buf[3]
    if not 1 <= k <= E.K_MAX:
        raise Refused(f"{k} offers in the frame")
    need = 8 + 2 * n_ctx + 2 * n_offer * k + 2
    if len(buf) < need:
        raise Refused("frame shorter than its header says")
    if struct.unpack("<I", buf[4:8])[0] != schema:
        raise Refused("the sender means other features than this model")
    if crc16(buf[:need - 2]) != struct.unpack("<H", buf[need - 2:need])[0]:
        raise Refused("checksum")
    c = np.array(struct.unpack(f"<{n_ctx}h", buf[8:8 + 2 * n_ctx]), dtype=np.int64)
    x = np.array(struct.unpack(f"<{n_offer * k}h", buf[8 + 2 * n_ctx:need - 2]), dtype=np.int64).reshape(k, n_offer)
    return c, x


def decide_from_messages(model: "E.EdgeInt", base: BaseRecord, offers: Sequence[OfferRecord], messages: Dict[int, Tuple[str, Dict[str, Any]]],
                         registry: Dict[int, RegistryEntry], now_s: Optional[float] = None) -> Dict[str, Any]:
    """The whole way from makers' status messages to a decision. messages: vehicle id -> (family, message).
    Any refusal on the way gives the marketplace's choice: {"pick": 0, "refused": the reason}."""
    try:
        status = {vid: ADAPTERS[fam](msg, registry[vid], now_s) for vid, (fam, msg) in messages.items()}
        ctx, X = features_from_records(base, offers, status, registry)
        c, x = decode_frame(encode_frame(ctx, X, model.schema), model.schema)
    except (Refused, KeyError, TypeError, ValueError) as e:
        return {"pick": 0, "wanted": 0, "handed_back": True, "refused": str(e)}
    r = model.run_q(c, x)
    return {"pick": r["pick"], "wanted": r["wanted"], "handed_back": r["handed_back"], "refused": None,
            "skipped": {vid: s.skipped for vid, s in status.items() if s.skipped}}
