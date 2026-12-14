"""Host unit tests for Clock-Radio MicroPython firmware pure logic.

Hardware and MicroPython-specific modules (`machine`, `utime`, `network`,
`micropython`, `_thread`, `framebuf`) are narrowly stubbed on `sys.modules`
so `mi69`, `libraries.radio`, and `web_connectivity.web` can be imported
and tested on CPython without physical Pico W hardware.
"""

import os
import sys
import tempfile
import threading
import types
import unittest

FIRMWARE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "firmware")
)


def _install_micropython_stubs():
    if FIRMWARE_DIR not in sys.path:
        sys.path.insert(0, FIRMWARE_DIR)

    # micropython stub
    mp = types.ModuleType("micropython")
    mp.const = lambda x: x
    mp.alloc_emergency_exception_buf = lambda size: None
    sys.modules["micropython"] = mp

    # framebuf stub
    fb = types.ModuleType("framebuf")
    fb.MONO_VLSB = 0

    class FakeFrameBuffer:
        def __init__(self, buf, w, h, fmt):
            self.buf = buf
            self.w = w
            self.h = h
            self.ops = []

        def fill(self, c):
            self.ops.append(("fill", c))

        def fill_rect(self, x, y, w, h, c):
            self.ops.append(("fill_rect", x, y, w, h, c))

        def rect(self, x, y, w, h, c):
            self.ops.append(("rect", x, y, w, h, c))

        def text(self, s, x, y):
            self.ops.append(("text", s, x, y))

    fb.FrameBuffer = FakeFrameBuffer
    sys.modules["framebuf"] = fb

    # machine stub
    machine = types.ModuleType("machine")

    class FakePin:
        IN = 0
        OUT = 1
        PULL_UP = 2
        IRQ_FALLING = 1
        IRQ_RISING = 2

        def __init__(self, pin_id, mode=None, pull=None):
            self.pin_id = pin_id
            self._val = 1
            self.irq_handler = None

        def init(self, mode=None, value=0):
            self._val = value

        def value(self, v=None):
            if v is not None:
                self._val = v
            return self._val

        def __call__(self, v=None):
            return self.value(v)

        def irq(self, trigger=0, handler=None, hard=False):
            self.irq_handler = handler

    class FakeSPI:
        def __init__(self, *args, **kwargs):
            self.writes = []

        def init(self, **kwargs):
            pass

        def write(self, data):
            self.writes.append(bytes(data))

    class FakeI2C:
        instances = []

        def __init__(self, dev_id, scl=None, sda=None, freq=100000):
            self.dev_id = dev_id
            self.writes = []
            FakeI2C.instances.append(self)

        def writeto(self, addr, buf):
            self.writes.append((addr, bytes(buf)))

        def readfrom(self, addr, nbytes):
            return bytes(nbytes)

    class FakeRTC:
        def datetime(self, *args):
            return (2025, 7, 29, 2, 12, 0, 0, 0)

    class FakeTimer:
        PERIODIC = 1

        def __init__(self, idx):
            self.callback = None

        def init(self, period=1000, mode=1, callback=None):
            self.callback = callback

    machine.Pin = FakePin
    machine.SPI = FakeSPI
    machine.I2C = FakeI2C
    machine.RTC = FakeRTC
    machine.Timer = FakeTimer
    sys.modules["machine"] = machine

    # utime stub
    utime = types.ModuleType("utime")
    utime._now_ms = 0
    utime.ticks_ms = lambda: utime._now_ms
    utime.ticks_diff = lambda a, b: ((a - b + (1 << 29)) & ((1 << 30) - 1)) - (1 << 29)
    utime.sleep_ms = lambda ms: None
    sys.modules["utime"] = utime

    # MicroPython time.sleep_ms patch if ssd1306 imports time
    import time
    if not hasattr(time, "sleep_ms"):
        time.sleep_ms = lambda ms: None

    # network stub
    network = types.ModuleType("network")
    network.AP_IF = 1

    class FakeWLAN:
        def __init__(self, iface):
            self.iface = iface

        def config(self, **kwargs):
            pass

        def active(self, v=None):
            return True

        def ifconfig(self):
            return ("192.168.4.1", "255.255.255.0", "192.168.4.1", "192.168.4.1")

    network.WLAN = FakeWLAN
    sys.modules["network"] = network

    # _thread stub matching MicroPython's lock API (.locked(), .acquire(False))
    th = types.ModuleType("_thread")

    class MPLock:
        def __init__(self):
            self._lock = threading.Lock()

        def acquire(self, blocking=True):
            return self._lock.acquire(blocking)

        def release(self):
            self._lock.release()

        def locked(self):
            return self._lock.locked()

        def __enter__(self):
            self._lock.acquire()
            return self

        def __exit__(self, *args):
            self._lock.release()

    th.allocate_lock = MPLock
    th.start_new_thread = lambda fn, args: None
    sys.modules["_thread"] = th


class FirmwareLogicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_cwd = os.getcwd()
        cls._tmpdir = tempfile.TemporaryDirectory()
        os.chdir(cls._tmpdir.name)
        _install_micropython_stubs()
        import mi69
        import libraries.radio as radio_mod
        import web_connectivity.web as web_mod
        import config.resources as res_mod
        import utime

        cls.mi69 = mi69
        cls.radio_mod = radio_mod
        cls.web_mod = web_mod
        cls.res_mod = res_mod
        cls.utime = utime

    @classmethod
    def tearDownClass(cls):
        os.chdir(cls._orig_cwd)
        cls._tmpdir.cleanup()

    def test_radio_volume_bounds_including_100(self):
        r = self.radio_mod.Radio(101.9, 50, 0)
        self.assertTrue(r.SetVolume(0))
        self.assertEqual(r.Volume, 0)
        self.assertTrue(r.SetVolume(100))
        self.assertEqual(r.Volume, 15)
        self.assertFalse(r.SetVolume(-1))
        self.assertFalse(r.SetVolume(101))
        self.assertFalse(r.SetVolume("invalid"))

    def test_radio_frequency_and_channel_encoding(self):
        r = self.radio_mod.Radio(101.9, 50, 0)
        self.assertTrue(r.SetFrequency(88.0))
        self.assertTrue(r.SetFrequency(108.0))
        self.assertFalse(r.SetFrequency(87.9))
        self.assertFalse(r.SetFrequency(108.1))
        self.assertFalse(r.SetFrequency("abc"))

        # 101.9 MHz -> chan = round(1019) - 870 = 149 -> 0x25, 0x40
        code = r.ComputeChannelSetting(101.9)
        self.assertEqual(list(code), [149 >> 2, (149 & 0x03) << 6])

    def test_time_increment_rollover_and_format(self):
        d = {"Time": "23:59:59", "use24Hour": 1}
        t_str, ampm = self.mi69.increment_and_update_time(d)
        self.assertEqual(d["Time"], "00:00:00")
        self.assertEqual((t_str, ampm), ("00:00:00", ""))

        d2 = {"Time": "11:59:59", "use24Hour": 0}
        t_str, ampm = self.mi69.increment_and_update_time(d2)
        self.assertEqual(d2["Time"], "12:00:00")
        self.assertEqual((t_str, ampm), ("12:00:00", "PM"))

        d3 = {"Time": "23:59:59", "use24Hour": 0}
        t_str, ampm = self.mi69.increment_and_update_time(d3)
        self.assertEqual((t_str, ampm), ("12:00:00", "AM"))

        # Malformed time must not raise
        d_bad = {"Time": "bad", "use24Hour": 1}
        t_str, ampm = self.mi69.increment_and_update_time(d_bad)
        self.assertEqual(t_str, "bad")

    def test_alarm_24h_normalization_and_snooze_wrap(self):
        a = self.mi69.Alarm()
        self.assertEqual(a.to_24h(12, 0, "AM"), (0, 0))
        self.assertEqual(a.to_24h(12, 30, "PM"), (12, 30))
        self.assertEqual(a.to_24h(7, 45, "PM"), (19, 45))
        with self.assertRaises(ValueError):
            a.to_24h(13, 0, "AM")

        state = {
            "alarm_hour": 11,
            "alarm_minute": 58,
            "alarm_ampm": "PM",
            "snooze": 5,
            "cancelAlarm": 0,
            "Time": "23:58:00",
        }
        a.sync_from_dict(state)
        self.assertTrue(a.is_alarm(state))
        # Same minute must not retrigger
        self.assertFalse(a.is_alarm(state))
        # Next minute resets guard so next day works
        state["Time"] = "23:59:00"
        self.assertFalse(a.is_alarm(state))
        state["Time"] = "23:58:00"
        self.assertTrue(a.is_alarm(state))

        # Snooze across midnight (23:58 + 5m -> 00:03)
        self.mi69._alarmflag = True
        a.on_snooze()
        self.assertEqual((a.alarm_hour, a.alarm_minute), (0, 3))
        self.assertTrue(self.mi69._snoozeflag)
        self.assertFalse(self.mi69._alarmflag)
        self.mi69._snoozeflag = False

    def test_alarm_tolerates_empty_web_inputs(self):
        a = self.mi69.Alarm()
        a.sync_from_dict({"alarm_hour": "", "alarm_minute": "", "snooze": "", "cancelAlarm": ""})
        self.assertEqual((a.alarm_hour, a.alarm_minute, a.snooze_minutes), (0, 0, 5))

    def test_button_irq_debounce_short_and_long_press(self):
        pin = self.mi69.button
        self.mi69._btn_down_ms = None
        self.mi69._btn_short_req = False
        self.mi69._btn_long_req = False

        # Bounce (< 60 ms) ignored
        self.utime._now_ms = 100
        pin.value(0)
        self.mi69._button_irq(pin)
        self.utime._now_ms = 130
        pin.value(1)
        self.mi69._button_irq(pin)
        self.assertFalse(self.mi69._btn_short_req)
        self.assertFalse(self.mi69._btn_long_req)

        # Short press (200 ms)
        self.utime._now_ms = 1000
        pin.value(0)
        self.mi69._button_irq(pin)
        self.utime._now_ms = 1200
        pin.value(1)
        self.mi69._button_irq(pin)
        self.assertTrue(self.mi69._btn_short_req)
        self.mi69._btn_short_req = False

        # Long press across 30-bit ticks wraparound
        self.utime._now_ms = (1 << 30) - 500
        pin.value(0)
        self.mi69._button_irq(pin)
        self.utime._now_ms = 3000
        pin.value(1)
        self.mi69._button_irq(pin)
        self.assertTrue(self.mi69._btn_long_req)
        self.mi69._btn_long_req = False

    def test_edit_lock_does_not_block_json_io(self):
        self.assertTrue(self.res_mod._edit_lock.acquire(False))
        try:
            self.assertTrue(self.mi69.handle_json.write_json())
            self.assertTrue(self.mi69.handle_json.read_json())
        finally:
            self.res_mod._edit_lock.release()

    def test_http_request_parsing_and_length_bounds(self):
        class FakeConn:
            def __init__(self, chunks):
                self._chunks = list(chunks)

            def recv(self, n):
                if not self._chunks:
                    return b""
                return self._chunks.pop(0)

        conn = FakeConn([
            b"POST /volume HTTP/1.1\r\nContent-Length: 14\r\n\r\n{\"vol",
            b"ume\": 75}",
        ])
        req, body = self.web_mod.WebServer.receive_full_request(conn)
        method, path = self.web_mod.WebServer._parse_request_line(req)
        self.assertEqual((method, path), ("POST", "/volume"))
        self.assertEqual(body, '{"volume": 75}')

        bad_conn = FakeConn([
            b"POST /update HTTP/1.1\r\nContent-Length: 999999\r\n\r\n{}"
        ])
        with self.assertRaises(ValueError):
            self.web_mod.WebServer.receive_full_request(bad_conn)


if __name__ == "__main__":
    unittest.main(verbosity=2)
