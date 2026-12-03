"""Expedition Vehicles: writes data/descriptors/*.json (one file = one buildable vehicle). Never rename these files or
the mod id once people built the vehicles: the loader makes each vehicle's saved uid from "edenmod:<mod id>:<file name>".
All three use the game's land-vehicle class (ClassId 8), so driving, storage, charging in the Vehicle Hangar, headlights
and the engine-sound system are the game's own; the mod's code only tunes them (see src/vehicles/VehiclesMod.java).
Usage: python3 tools/gen_descriptors.py <data/descriptors folder>
"""
import json, os, sys, copy
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'data', 'descriptors')
os.makedirs(OUT, exist_ok=True)
TPL = json.load(open(os.path.join(HERE, 'descriptor-template.json')))

def jhash(s):
    h = 0
    for ch in s: h = (31 * h + ord(ch)) & 0xFFFFFFFF
    return h - (1 << 32) if h >= 1 << 31 else h

def model_uid(name): return jhash(name.replace('_', '-').replace(' ', '-') + ' FBX')

VEHICLE = 6   # game behaviour "Vehicle": enter / leave
WHEEL = 36    # game behaviour "Wheel": spins with the speed, the front pair also steers (parameter "true")

def part(uid, behaviour, ox=0.0, oy=0.0, oz=0.0, params=(), mode=0):
    return {"PartUid": uid, "CustomBehaviourId": behaviour, "ActivationMode": mode, "AngleX": 0.0, "AngleY": 0.0,
            "AngleZ": 0.0, "OffsetX": ox, "OffsetY": oy, "OffsetZ": oz, "Scale": 1.0, "NoColliders": False,
            "Parameters": list(params)}

def wheels(model, x, y, zf, zr):
    uid = model_uid(model)
    return [part(uid, WHEEL, sx * x, y, z, ['true' if z == zf else 'false']) for z in (zf, zr) for sx in (1, -1)]

def vehicle(fname, name, text, body, wheel_parts, inv, inv_in, height):
    d = copy.deepcopy(TPL)
    d['Name'] = name; d['Description'] = text
    m = part(model_uid(body), VEHICLE, mode=1)
    if wheel_parts: m['Childrens'] = wheel_parts
    d['Main'] = m
    d['ClassId'] = 8                       # land vehicle, like the game's rover
    d['PositionOnGrid'] = True; d['AngleOnGrid'] = False; d['PlaceOnGround'] = True; d['DefaultAngleAdd'] = 90.0
    d['ElementSize'] = 0.2385; d['ClothY'] = height
    d['InventoryMaxAmount'] = inv; d['InventoryMaxAmountIn'] = inv_in; d['InventoryMaxAmountOut'] = inv - inv_in
    d['Price'] = 200; d['UpdateRate'] = 0.1; d['IsPersistent'] = True
    with open(os.path.join(OUT, fname + '.json'), 'w') as f: json.dump(d, f, indent=2)
    print(fname, '->', name)

vehicle('vehicles-rover', 'Expedition Rover',
        'Two-seat open-frame rover with roof lamps, more grip and a little more speed than the standard rover.',
        'VhRoverBody', wheels('VhRoverWheel', 1.18, 0.48, 1.30, -1.30), 39, 3, 2.2)
vehicle('vehicles-truck', 'Cargo Truck',
        'Slow, heavy two-seat truck with a large cargo box. Carries three times what a rover does.',
        'VhTruckBody', wheels('VhTruckWheel', 1.06, 0.55, 1.25, -1.25), 120, 3, 3.0)
vehicle('vehicles-hover', 'Hover Bike',
        'Fast, light twin-nacelle bike for one rider and a passenger. Glides over calm water. Small storage.',
        'VhHoverBody', [], 15, 3, 1.6)
