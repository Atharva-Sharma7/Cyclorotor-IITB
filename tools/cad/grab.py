"""Capture the AutoCAD window (brings it to front briefly, then restores focus).
Usage: python tools/cad/grab.py out.png"""
import subprocess, sys, time
import win32api, win32con, win32gui, win32process
from PIL import ImageGrab
pids = [int(l.split(',')[1].strip('"')) for l in subprocess.check_output(
    'tasklist /FI "IMAGENAME eq acad.exe" /FO CSV /NH', text=True).splitlines() if l.strip()]
hw = []
win32gui.EnumWindows(lambda h, _: hw.append(h) if (win32gui.IsWindowVisible(h) and
    win32gui.GetClassName(h).startswith("Afx") and
    win32process.GetWindowThreadProcessId(h)[1] in pids) else None, None)
h, prev = hw[0], win32gui.GetForegroundWindow()
win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
win32gui.ShowWindow(h, 9); win32gui.SetForegroundWindow(h)
win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
time.sleep(1.0)
ImageGrab.grab(bbox=win32gui.GetWindowRect(h), all_screens=True).save(sys.argv[1])
try:
    win32api.keybd_event(win32con.VK_MENU, 0, 0, 0); win32gui.SetForegroundWindow(prev)
    win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
except Exception:
    pass
print("saved", sys.argv[1])
