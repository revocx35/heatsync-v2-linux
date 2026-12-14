import importlib.machinery
import importlib.util
import os
import unittest
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
_loader = importlib.machinery.SourceFileLoader("heatsync_display", os.path.join(HERE, "..", "heatsync-display"))
_spec = importlib.util.spec_from_loader("heatsync_display", _loader)
hd = importlib.util.module_from_spec(_spec)
_loader.exec_module(hd)

NOW = datetime(2026, 12, 14, 14, 5, 33)


class FrameTest(unittest.TestCase):
    def test_header_and_length(self):
        f = hd.frame(59, now=NOW)
        self.assertEqual(len(f), 65)                       # report id + 64-byte report
        self.assertEqual(f[:4], bytes([0, 0, 1, 2]))       # report id 0, opcode 01 02

    def test_slot0_is_shown_value(self):
        f = hd.frame(59.25, gpu_temp=61, now=NOW)
        self.assertEqual(f[4], 59)
        self.assertEqual(f[5], 25)                         # fractional part x100
        self.assertEqual(f[4 + 10], 61)

    def test_clamped_to_byte(self):
        self.assertEqual(hd.frame(400, now=NOW)[4], 255)
        self.assertEqual(hd.frame(-5, now=NOW)[4], 0)

    def test_identical_inputs_identical_frames(self):
        later = NOW.replace(second=59)                     # seconds must not change the frame
        self.assertEqual(hd.frame(50, now=NOW), hd.frame(50, now=later))

    def test_split_fields(self):
        f = hd.frame(50, cpu_mhz=5234, gpu_w=304.5, fan_rpm=1450, now=NOW)
        v = f[4:]
        self.assertEqual((v[6], v[7]), (52, 34))
        self.assertEqual((v[32], v[14], v[15]), (3, 4, 50))
        self.assertEqual((v[18], v[19]), (14, 50))
        self.assertEqual((v[22], v[23], v[24], v[25], v[26], v[27]), (20, 26, 12, 14, 14, 5))


class SmootherTest(unittest.TestCase):
    def test_deadband(self):
        s = hd.Smoother(3)
        s.shown = s.update(50)
        self.assertEqual(s.shown, 50)
        self.assertEqual(s.update(50.6), 50)               # avg 50.3: inside deadband
        self.assertEqual(s.update(53), 51)                 # avg 51.2: moved


if __name__ == "__main__":
    unittest.main()
