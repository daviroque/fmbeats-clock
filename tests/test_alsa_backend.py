import ctypes
import unittest
from fmbeats_clock.alsa_backend import Event, RealTime

class AlsaLayoutTests(unittest.TestCase):
    def test_event_layout_matches_alsa_64_byte_event(self):
        self.assertEqual(ctypes.sizeof(Event), 64)
        self.assertEqual(Event.time.offset, 4)
        self.assertEqual(ctypes.sizeof(RealTime), 8)

if __name__ == "__main__":
    unittest.main()
