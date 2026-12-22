"""Restaurant-only actions. The menu stays with the guest; water is set down."""
import math
from boarding_motion import smooth, mix

ROLE_MAP = {"guest": "traveler", "server": "staff", None: None}
MENU_REST = (735., 575.)
MENU_ORDER = (785., 548.)
WATER_START = (1120., 588.)
WATER_TABLE = (1030., 600.)  # glass base sits at tabletop y=670
SERVER_REST = (1160., 628.)

def map_speakers(records):
    return [dict(record, speaker=ROLE_MAP[record['speaker']]) for record in records]

def action_times(cues):
    if [c['dialogue_id'] for c in cues] != [f'd{i}' for i in range(1, 7)]:
        raise ValueError('restaurant requires six ordered dialogue cues')
    if [c['speaker'] for c in cues] != ['server', 'guest'] * 3:
        raise ValueError('restaurant role mismatch')
    if any(not math.isfinite(c['start']) or not math.isfinite(c['end']) or c['end'] <= c['start'] for c in cues):
        raise ValueError('invalid cue duration')
    if any(a['end'] > b['start'] for a, b in zip(cues, cues[1:])):
        raise ValueError('overlapping cues')
    return (cues[1]['start'], cues[1]['end'], cues[3]['start'],
            cues[3]['end'], cues[4]['start'], cues[5]['start'], cues[5]['end'])

def restaurant_state(t, times):
    order, ordered, water, placed, released, bill, finish = times
    menu_q = smooth((t-order)/.6)*(1-smooth((t-ordered)/.6))
    bill_q = smooth((t-bill)/.6)*(1-smooth((t-finish)/.6))
    menu = mix(MENU_REST, MENU_ORDER, max(menu_q, bill_q*.65))
    glass = mix(WATER_START, WATER_TABLE, smooth((t-water)/(placed-water)))
    hold = (glass[0]+31, glass[1]+35)
    if t < water:
        phase, hand, owner = 'menu', hold, 'staff'
    elif t < placed:
        phase, hand, owner = 'serve', hold, 'staff'
    elif t < released:
        phase, hand, owner = 'release', mix(hold, SERVER_REST, smooth((t-placed)/max(released-placed,.001))), 'table'
    else:
        phase, hand, owner = ('bill-request' if t >= bill else 'water-ready'), SERVER_REST, 'table'
    return dict(phase=phase, menu=menu, guest_palm=(menu[0], menu[1]+45),
                glass=glass, server_palm=hand, glass_owner=owner)
