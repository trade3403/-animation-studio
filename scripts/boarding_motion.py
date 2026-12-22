"""Boarding-only action adapter; one traveler-owned pass, no passport timeline."""
import math

REST = (760.0, 565.0)
SCAN = (850.0, 560.0)
SCANNER = (925.0, 580.0)


def smooth(q):
    q = max(0.0, min(1.0, q))
    return q*q*(3-2*q)


def mix(a, b, q):
    return tuple(x+(y-x)*q for x, y in zip(a, b))


def action_times(cues):
    by_id = {c['dialogue_id']: c for c in cues}
    if len(cues) != 8 or len(by_id) != 8 or set(by_id) != {f'd{i}' for i in range(1, 9)}:
        raise ValueError('boarding requires eight unique dialogue cues')
    times = (by_id['d3']['start'], by_id['d4']['start']+.25,
             by_id['d4']['end'], by_id['d5']['end'],
             by_id['d7']['start'], by_id['d7']['end'])
    if not all(a < b for a, b in zip(times, times[1:])):
        raise ValueError('invalid boarding action intervals')
    return times


def boarding_state(t, times):
    present, contact, release, returned, point, finish = times
    if t < present:
        phase, pos = 'hold', REST
    elif t < contact:
        phase, pos = 'present', mix(REST, SCAN, smooth((t-present)/(contact-present)))
    elif t < release:
        phase, pos = 'scan', SCAN
    elif t < returned:
        phase, pos = 'return', mix(SCAN, REST, smooth((t-release)/(returned-release)))
    else:
        phase, pos = 'ready', REST
    # The pass barcode center is its scanner contact anchor; left edge is gripped.
    return {'phase': phase, 'owner': 'traveler', 'pass': pos,
            'palm': (pos[0], pos[1]+20), 'barcode': (pos[0]+75, pos[1]+20),
            'accepted': t >= release,
            'point': smooth((t-point)/.45)*(1-smooth((t-finish)/.45))}


def elbow(shoulder, palm, upper, lower, side):
    dx, dy = palm[0]-shoulder[0], palm[1]-shoulder[1]
    distance = math.hypot(dx, dy)
    if not abs(upper-lower) < distance < upper+lower:
        raise ValueError('unreachable boarding palm')
    along = (upper*upper-lower*lower+distance*distance)/(2*distance)
    height = side*math.sqrt(max(0, upper*upper-along*along))
    return (shoulder[0]+(along*dx-height*dy)/distance,
            shoulder[1]+(along*dy+height*dx)/distance)
