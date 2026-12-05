from deskos.audio.gestures import GestureDispatcher, GestureRecognizer

def test_slow_double_tap_is_action():
    g = GestureRecognizer(.55, .28); g.add_tap(1); g.add_tap(1.4)
    assert g.pop_gesture(2) == (2, False)

def test_quick_double_tap_is_switch():
    g = GestureRecognizer(.55, .28); g.add_tap(1); g.add_tap(1.2)
    assert g.pop_gesture(2) == (2, True)

def test_four_tap_recognition():
    g = GestureRecognizer(.55, .28)
    for t in (1, 1.4, 1.8, 2.2): g.add_tap(t)
    assert g.pop_gesture(3) == (4, False)

def test_mode_switch_and_exit():
    calls = []; d = GestureDispatcher("LAUNCHER", ("LAUNCHER", "MEDIA"), lambda m, n: calls.append((m, n)))
    assert d.dispatch(2, quick=True) is False and d.mode == "MEDIA"
    d.dispatch(2, quick=False); assert calls == [("MEDIA", 2)]
    assert d.dispatch(5) is True
