import sys
import threading
from PyQt6.QtCore import QThread, pyqtSignal
from core.logger import logger

if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    WM_HOTKEY = 0x0312
    WM_QUIT = 0x0012
    WM_APP_RELOAD = 0x8001

    MOD_ALT = 0x0001
    MOD_CONTROL = 0x0002
    MOD_SHIFT = 0x0004
    MOD_WIN = 0x0008
    MOD_NOREPEAT = 0x4000

    PM_NOREMOVE = 0x0000

    VK_MAP = {
        "left": 0x25,
        "up": 0x26,
        "right": 0x27,
        "down": 0x28,
        "home": 0x24,
        "end": 0x23,
        "pgup": 0x21,
        "pageup": 0x21,
        "pgdown": 0x22,
        "pagedown": 0x22,
        "ins": 0x2D,
        "insert": 0x2D,
        "del": 0x2E,
        "delete": 0x2E,
        "space": 0x20,
        "tab": 0x09,
        "return": 0x0D,
        "enter": 0x0D,
        "esc": 0x1B,
        "escape": 0x1B,
        "backspace": 0x08,
        "pause": 0x13,
        "print": 0x2C,
        "capslock": 0x14,
        "numlock": 0x90,
        "scrolllock": 0x91,
    }
    for _i in range(1, 25):
        VK_MAP[f"f{_i}"] = 0x70 + (_i - 1)


def _parse_qt_sequence(seq_str: str):
    """Parse a Qt PortableText shortcut string (e.g. 'Alt+Right') into (modifiers, vk)."""
    if sys.platform != "win32" or not seq_str:
        return None

    parts = [p.strip() for p in seq_str.split("+") if p.strip()]
    if not parts:
        return None

    modifiers = 0
    key_part = None

    for part in parts:
        low = part.lower()
        if low == "alt":
            modifiers |= MOD_ALT
        elif low in ("ctrl", "control"):
            modifiers |= MOD_CONTROL
        elif low == "shift":
            modifiers |= MOD_SHIFT
        elif low in ("meta", "win", "windows"):
            modifiers |= MOD_WIN
        else:
            key_part = part

    if not key_part:
        return None

    k_low = key_part.lower()
    vk = None
    if k_low in VK_MAP:
        vk = VK_MAP[k_low]
    elif len(key_part) == 1:
        ch = key_part.upper()
        if ("A" <= ch <= "Z") or ("0" <= ch <= "9"):
            vk = ord(ch)
        else:
            res = user32.VkKeyScanW(ord(key_part))
            if res != -1:
                vk = res & 0xFF

    if vk is None:
        return None

    return (modifiers | MOD_NOREPEAT, vk)


class HotkeyListener(QThread):
    """Listens for global keyboard shortcuts system-wide via native WinAPI RegisterHotKey."""

    toggle_overlay = pyqtSignal()
    request_god_change = pyqtSignal()
    next_build_requested = pyqtSignal()
    prev_build_requested = pyqtSignal()
    toggle_click_through = pyqtSignal()
    toggle_source = pyqtSignal()
    trigger_auto_search = pyqtSignal()
    toggle_size_mode = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.keybinds = {}
        self.running = True
        self._lock = threading.Lock()
        self._ready_event = threading.Event()
        self._thread_id = None
        self._id_to_action = {}

        self.action_to_signal = {
            "show_hide": self.toggle_overlay,
            "lock_unlock": self.toggle_click_through,
            "next_build": self.next_build_requested,
            "prev_build": self.prev_build_requested,
            "quick_auto_search": self.trigger_auto_search,
            "quick_search": self.request_god_change,
            "toggle_size": self.toggle_size_mode,
            "toggle_source": self.toggle_source,
        }

    def update_hotkeys(self, new_keybinds):
        """Updates shortcuts on the fly, signalling the listener thread to re-register."""
        with self._lock:
            self.keybinds = dict(new_keybinds or {})
            tid = self._thread_id

        if sys.platform == "win32" and self.isRunning() and tid:
            user32.PostThreadMessageW(tid, WM_APP_RELOAD, 0, 0)

    def _register_all(self):
        with self._lock:
            items = list(self.keybinds.items())

        hk_id = 1
        for action, qt_seq_str in items:
            if action not in self.action_to_signal or not qt_seq_str:
                continue
            parsed = _parse_qt_sequence(qt_seq_str)
            if not parsed:
                logger.error(f"[Hotkeys] Nieobsługiwany skrót: '{qt_seq_str}' dla '{action}'")
                continue
            modifiers, vk = parsed
            ok = user32.RegisterHotKey(None, hk_id, modifiers, vk)
            if ok:
                self._id_to_action[hk_id] = action
                logger.info(f"[Hotkeys] Zarejestrowano skrót (WinAPI): '{qt_seq_str}' dla '{action}'")
                hk_id += 1
            else:
                err = kernel32.GetLastError()
                logger.error(f"[Hotkeys] BŁĄD rejestracji skrótu '{qt_seq_str}' dla '{action}' (WinError={err})")

    def _unregister_all(self):
        for hk_id in list(self._id_to_action.keys()):
            try:
                user32.UnregisterHotKey(None, hk_id)
            except Exception:
                pass
        self._id_to_action.clear()

    def run(self):
        if sys.platform != "win32":
            self._ready_event.set()
            return

        self._ready_event.clear()
        self._thread_id = kernel32.GetCurrentThreadId()
        msg = wintypes.MSG()
        # Force creation of the thread message queue before signalling readiness
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_NOREMOVE)
        self._ready_event.set()

        try:
            self._register_all()
            while self.running:
                ret = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                if ret <= 0:
                    break
                if msg.message == WM_HOTKEY:
                    action = self._id_to_action.get(msg.wParam)
                    if action and action in self.action_to_signal:
                        self.action_to_signal[action].emit()
                elif msg.message == WM_APP_RELOAD:
                    self._unregister_all()
                    self._register_all()
        finally:
            self._unregister_all()
            self._thread_id = None

    def stop(self):
        """Safely disable listener and unregister all hotkeys."""
        self.running = False
        if sys.platform == "win32" and self.isRunning():
            self._ready_event.wait(timeout=0.5)
            tid = self._thread_id
            if tid:
                try:
                    user32.PostThreadMessageW(tid, WM_QUIT, 0, 0)
                except Exception:
                    pass
            self.wait(2000)
