"""Shared synchronization primitives for firmware threads."""

import _thread

# Short-lived mutex protecting JSON state file reads/writes across cores.
_lock = _thread.allocate_lock()

# Session lock indicating the web UI is currently in Edit mode.
# Kept separate from `_lock` so Core 0 never stalls while a user edits settings.
_edit_lock = _thread.allocate_lock()
