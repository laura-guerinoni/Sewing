"""The private part of the site: my measurements (mine.js) and the text of the four presentations (talks_text.py).
They are kept locked in private.lock, and the pages built from them are locked with the same password: see lock.mjs.
The builders use them through these three functions."""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); PRIV = os.path.join(H, '.private')


def _node(*a):
    return subprocess.run(['node', os.path.join(H, 'lock.mjs'), *a], cwd=H).returncode


def path(name):
    "where a private file is, unlocked into source/.private/ if it isn't yet"
    p = os.path.join(PRIV, name)
    if not os.path.exists(p) and (_node('open') or not os.path.exists(p)):
        sys.exit(f'Can’t build without the private file {name}. Run: node lock.mjs key')
    return p


def lock(files):
    "replace built pages with locked ones; if that fails, never leave them open"
    if _node('pages', *files):
        for f in files:
            if os.path.exists(f): os.remove(f)
        sys.exit('The private pages were removed, not published open. Run: node lock.mjs key')


def lock_data(src, out):
    if _node('data', src, out):
        sys.exit('Can’t lock ' + os.path.basename(src) + '. Run: node lock.mjs key')
