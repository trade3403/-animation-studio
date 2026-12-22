import unittest
from hotel_motion import action_times,hotel_state
from scene_config import load_scene
from render_hotel import build_scene,apply_action
class HotelTest(unittest.TestCase):
    def test_motion(self):
        cues=[dict(dialogue_id=f'd{i+1}',speaker=['receptionist','guest'][i%2],start=i*3,end=i*3+2.5) for i in range(6)]
        times=action_times(cues)
        root,nodes,*parts=build_scene(load_scene('hotel-checkin','v1'))
        for i in range(540):
            state=hotel_state(i/30,times)
            self.assertEqual(state['id_owner'],'guest')
            self.assertLess(apply_action(state,dict(traveler=0,staff=0),*parts),.001)
        self.assertEqual(hotel_state(18,times)['glass_owner'],'table')
if __name__=='__main__': unittest.main()
