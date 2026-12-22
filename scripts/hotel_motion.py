"""Hotel ID presentation and return, with guest retaining ownership."""
import math
from boarding_motion import smooth, mix
def map_speakers(records):
    roles={'guest':'traveler','receptionist':'staff',None:None}
    return [dict(r,speaker=roles[r['speaker']]) for r in records]
def action_times(cues):
    if [c['dialogue_id'] for c in cues]!=[f'd{i}' for i in range(1,7)] or [c['speaker'] for c in cues]!=['receptionist','guest']*3:
        raise ValueError('hotel cue mismatch')
    if any(not math.isfinite(c['start']) or not math.isfinite(c['end']) or c['end']<=c['start'] for c in cues) or any(a['end']>b['start'] for a,b in zip(cues,cues[1:])):
        raise ValueError('invalid cue timing')
    return cues[3]['start'],cues[3]['end'],cues[4]['start'],cues[4]['end'],cues[5]['start'],cues[5]['end']
def hotel_state(t,times):
    start,shown,room,returned,question,end=times
    q=smooth((t-start)/(shown-start))*(1-smooth((t-room)/(returned-room)))
    card=mix((735.,575.),(825.,550.),q)
    key=mix((1120.,588.),(1030.,600.),smooth((t-room)/(returned-room)))
    hold=(key[0]+31,key[1]+35)
    hand=hold if t<returned else mix(hold,(1160.,628.),smooth((t-returned)/max(question-returned,.001)))
    phase='hold' if t<start else 'present' if t<shown else 'inspect' if t<room else 'return' if t<returned else 'ready'
    return dict(phase=phase,menu=card,guest_palm=(card[0],card[1]+45),glass=key,server_palm=hand,glass_owner='staff' if t<returned else 'table',id_owner='guest')
