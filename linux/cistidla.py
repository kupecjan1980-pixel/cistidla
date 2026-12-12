#!/usr/bin/env python3
"""Čistidla: two buttons. JAR = a light clean, SOLVINA = as much space as can be freed safely.

Neither touches documents, photos, downloads, passwords, form data, cookies or history: only the folders listed
here are cleaned. An open browser is closed first when the user agrees (asked to
end, never killed) and opened again with its tabs; otherwise it is left out and named. `cistidla.py --cli jar|solvina` runs without a window."""
import os
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time

HOME = os.path.expanduser("~")
HERE = os.path.dirname(os.path.realpath(__file__))
DAY = 86400
h = lambda *p: os.path.join(HOME, *p)
# name: (process names, cache folders, profile roots of the Chromium kind)
BROWSERS = {
    "Brave": (("brave",), (".cache/BraveSoftware", ".var/app/com.brave.Browser/cache"),
              (".config/BraveSoftware/Brave-Browser", ".config/BraveSoftware/Brave-Origin", ".var/app/com.brave.Browser/config/BraveSoftware/Brave-Browser")),
    "Chrome": (("chrome",), (".cache/google-chrome", ".var/app/com.google.Chrome/cache"),
               (".config/google-chrome", ".var/app/com.google.Chrome/config/google-chrome")),
    "Chromium": (("chromium", "chromium-browse"), (".cache/chromium", ".var/app/org.chromium.Chromium/cache"),
                 (".config/chromium", ".var/app/org.chromium.Chromium/config/chromium")),
    "Edge": (("msedge",), (".cache/microsoft-edge", ".var/app/com.microsoft.Edge/cache"),
             (".config/microsoft-edge", ".var/app/com.microsoft.Edge/config/microsoft-edge")),
    "Firefox": (("firefox", "firefox-bin"), (".cache/mozilla", ".var/app/org.mozilla.firefox/cache"), ()),
}
# Run as root by SOLVINA (through the system's password window); fixed text, nothing from the user goes in
ROOT = """export LC_ALL=C
journalctl --rotate; journalctl --vacuum-time=7d
find /var/lib/systemd/coredump -xdev -type f -delete
command -v rpm-ostree >/dev/null && rpm-ostree cleanup -bm
command -v dnf >/dev/null && [ ! -e /run/ostree-booted ] && dnf -q clean packages
command -v pacman >/dev/null && command -v paccache >/dev/null && paccache -rk2
exit 0"""


def main_processes(names: tuple) -> dict[int, list[str]]:
    """The browser's own processes (not their helpers, not those with a separate profile): pid -> command line"""
    out = {}
    for p in os.listdir("/proc"):
        try:
            if p.isdigit() and os.stat(f"/proc/{p}").st_uid == os.getuid():
                with open(f"/proc/{p}/comm") as f:
                    if f.read().strip() not in names:
                        continue
                with open(f"/proc/{p}/cmdline", "rb") as f:
                    args = f.read().decode(errors="replace").replace("\0", " ").split()
                if args and not any(a.startswith(("--type=", "--user-data-dir", "-contentproc", "--monitor")) for a in args):
                    out[int(p)] = args
        except OSError:
            pass
    return out


def open_browsers() -> list[str]:
    return [n for n, (names, _, _) in BROWSERS.items() if main_processes(names)]


def close_browsers(say) -> list[list[str]]:
    """Asks the open browsers to end; the commands that open them again come back"""
    again = []
    for name, (names, caches, _) in BROWSERS.items():
        procs = main_processes(names)
        if not procs:
            continue
        say(f"Zavírám {name}, za chvíli ho zase otevřu…")
        flags = [] if name == "Firefox" else ["--restore-last-session"]
        cmds = []
        for pid in procs:
            try:
                with open(f"/proc/{pid}/cgroup") as f:
                    flat = "app-flatpak-" in f.read()
                cmd = ["flatpak", "run", caches[1].split("/")[2]] if flat else [next((w for w in (*names, f"{names[0]}-browser", "google-chrome-stable", "microsoft-edge-stable")
                                                                                       if shutil.which(w)), os.readlink(f"/proc/{pid}/exe"))]
                if cmd + flags not in cmds:
                    cmds.append(cmd + flags)
            except OSError:
                pass
        for pid in procs:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
        for _ in range(80):
            if not main_processes(names):
                again += cmds
                time.sleep(1)
                break
            time.sleep(.25)
    return again


def reopen(cmds: list[list[str]]) -> None:
    for c in cmds:
        try:
            subprocess.Popen(c, start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass


def wipe(root: str, older: float = 0, skip: tuple = ()) -> int:
    """The files under root deleted (root itself kept); links are never followed, other disks never entered."""
    if os.path.islink(root) or not os.path.isdir(root):
        return 0
    freed, limit, dev, me = 0, time.time() - older, os.lstat(root).st_dev, os.getuid()
    for d, dirs, files in os.walk(root, topdown=True):
        dirs[:] = [x for x in dirs if os.path.join(d, x) not in skip and not os.path.ismount(os.path.join(d, x))]
        for f in files:
            p = os.path.join(d, f)
            try:
                s = os.lstat(p)
                if s.st_dev != dev or s.st_uid != me or not (stat.S_ISREG(s.st_mode) or stat.S_ISLNK(s.st_mode)):
                    continue
                if older and max(s.st_mtime, s.st_ctime) > limit:
                    continue
                os.remove(p)
                freed += s.st_blocks * 512 if s.st_nlink == 1 else 0
            except OSError:
                pass
    if not older:
        for d, dirs, files in os.walk(root, topdown=False):
            if d != root and d not in skip:
                try:
                    os.rmdir(d)
                except OSError:
                    pass
    return freed


def profiles(root: str) -> list[str]:
    try:
        return [e.path for e in os.scandir(root) if e.is_dir(follow_symlinks=False) and os.path.exists(os.path.join(e.path, "Preferences"))]
    except OSError:
        return []


def free_space() -> int:
    s = os.statvfs(HOME)
    return s.f_bavail * s.f_frsize


def clean(deep: bool, say=lambda s: None) -> tuple[int, list[str]]:
    """(bytes freed, notes for the user)"""
    freed, notes, opened_now = 0, [], open_browsers()
    say("Umývám prohlížeče…")
    open_dirs, opened = [], []
    for name, (names, caches, roots) in BROWSERS.items():
        have = [h(c) for c in caches if os.path.isdir(h(c))]
        if name in opened_now:
            open_dirs += have
            if have:
                opened.append(name)
            continue
        for c in have:
            freed += wipe(c)
        for r in roots:
            for p in profiles(h(r)):
                for c in ("Cache", "Code Cache", "GPUCache", "DawnCache", "DawnGraphiteCache", "DawnWebGPUCache") + (("Service Worker/CacheStorage",) if deep else ()):
                    freed += wipe(os.path.join(p, c))
    say("Umývám náhledy a dočasné soubory…")
    freed += wipe(h(".cache", "thumbnails"))
    for t in ("/tmp", "/var/tmp"):
        freed += wipe(t, 7 * DAY)
    if deep:
        say("Vysypávám koš…")
        freed += wipe(h(".local/share/Trash/files")) + wipe(h(".local/share/Trash/info"))
        say("Drhnu odložená data programů…")
        freed += wipe(h(".cache"), DAY, tuple(open_dirs))
        try:
            apps = os.listdir(h(".var/app"))
        except OSError:
            apps = []
        for a in apps:
            c = h(".var/app", a, "cache")
            if c not in open_dirs:
                freed += wipe(c, DAY)
        before = free_space()
        say("Odstraňuji nepoužívané části programů…")
        try:
            subprocess.run(["flatpak", "uninstall", "--user", "--unused", "-y", "--noninteractive"], capture_output=True, timeout=900)
            subprocess.run(["flatpak", "uninstall", "--system", "--unused", "-y", "--noninteractive"], capture_output=True, timeout=900)
        except (OSError, subprocess.SubprocessError):
            pass
        say("Drhnu systém… (zadejte heslo počítače)")
        try:
            if subprocess.run(["pkexec", "/bin/sh", "-c", ROOT], capture_output=True, timeout=1800).returncode:
                notes.append("Systém jsem vynechala (bez hesla).")
        except (OSError, subprocess.SubprocessError):
            notes.append("Systém se vyčistit nepodařilo.")
        freed += max(0, free_space() - before)
    if opened:
        notes.append(f"Otevřený prohlížeč ({', '.join(opened)}) jsem vynechala. Zavřete ho a klikněte znovu.")
    return freed, notes


def human(n: float) -> str:
    for u in ("B", "kB", "MB", "GB"):
        if n < 1000 or u == "GB":
            return (f"{n:.0f} {u}" if u in ("B", "kB") else f"{n:.1f} {u}").replace(".", ",")
        n /= 1000


def result(deep: bool, freed: int, notes: list[str]) -> str:
    return f"{'SOLVINA' if deep else 'JAR'}: hotovo, uvolněno {human(freed)}. Volné místo: {human(free_space())}." + "".join("  " + n for n in notes)


def play(img: str):
    """SOLVINA's sound: the user's own solvina.mp3 / .wav / .ogg next to the app, or the scrubbing brush"""
    own = [os.path.join(HERE, "solvina" + e) for e in (".mp3", ".wav", ".ogg")]
    f = next((p for p in own if os.path.isfile(p)), os.path.join(img, "drhnuti.wav"))
    for cmd in (["pw-play"], ["ffplay", "-nodisp", "-autoexit", "-v", "quiet"], ["paplay"]):
        if shutil.which(cmd[0]):
            return subprocess.Popen([*cmd, f], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return None


def window() -> None:
    import gi
    gi.require_version("Gtk", "4.0")
    gi.require_version("Gdk", "4.0")
    from gi.repository import Gdk, Gio, GLib, Gtk
    img = os.path.join(HERE, "img") if os.path.isdir(os.path.join(HERE, "img")) else os.path.join(HERE, "..", "img")

    def start(app):
        if app.get_active_window():
            return app.get_active_window().present()
        win = Gtk.ApplicationWindow(application=app, title="Čistidla", resizable=False)
        tall = max((m.get_geometry().height for m in Gdk.Display.get_default().get_monitors()), default=1080)
        k = min(1.0, (tall - 130) / 880)
        css = Gtk.CssProvider()
        css.load_from_string(f"""button.vyrobek {{ background: none; border: none; box-shadow: none; padding: 0; outline-offset: 2px;
            transition: 180ms; }} button.vyrobek:hover {{ filter: brightness(1.07); transform: translateY(-8px) scale(1.025); }}
            button.vyrobek:active {{ transform: scale(.98); }} button.vyrobek:disabled {{ filter: grayscale(.6) opacity(.75); }}
            label.stav {{ color: #fff3d6; font-size: {17 * k:.0f}px; font-weight: 600; }}""")
        Gtk.StyleContext.add_provider_for_display(win.get_display(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        fixed = Gtk.Fixed()

        def pic(name, w, hh):
            p = Gtk.Picture.new_for_filename(os.path.join(img, name))
            p.set_can_shrink(True)
            p.set_size_request(int(w * k), int(hh * k))
            box = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.EXTERNAL, vscrollbar_policy=Gtk.PolicyType.EXTERNAL, child=p)
            box.set_size_request(int(w * k), int(hh * k))
            box.set_can_target(False)
            return box
        fixed.put(pic("pozadi.png", 1100, 880), 0, 0)
        status = Gtk.Label(label="Klikněte na výrobek, kterým chcete počítač umýt.", wrap=True, justify=Gtk.Justification.CENTER)
        status.add_css_class("stav")
        status.set_size_request(int(1012 * k), int(52 * k))
        buttons = []

        def run(deep, close):
            for b in buttons:
                b.set_sensitive(False)

            def work():
                say, again = lambda s: GLib.idle_add(status.set_label, s), []
                try:
                    if close:
                        again = close_browsers(say)
                    text = result(deep, *clean(deep, say))
                except Exception as e:  # (shown, so the buttons never stay grey)
                    text = f"Něco se nepovedlo: {e}"
                reopen(again)

                def done():
                    status.set_label(text)
                    for b in buttons:
                        b.set_sensitive(True)
                GLib.idle_add(done)
            threading.Thread(target=work, daemon=True).start()

        def start_clean(deep):
            """An open browser: what will happen is said first"""
            names = open_browsers()
            if not names:
                return run(deep, False)
            d = Gtk.AlertDialog(message=f"Otevřený prohlížeč: {', '.join(names)}", buttons=["Nedělat nic", "Nechat otevřený", "Zavřít a umýt"], cancel_button=0, default_button=2,
                                detail="Aby šel umýt, Čistidla ho teď zavřou a po umytí zase otevřou i s kartami. Hesla zůstanou.\n"
                                       + ("Ve Firefoxu karty vrátíte přes Historie → Obnovit předchozí relaci.\n" if "Firefox" in names else "")
                                       + "Rozepsané zprávy a formuláře si nejdřív uložte nebo odešlete.")

            def chosen(dd, r):
                n = dd.choose_finish(r)
                if n:
                    run(deep, n == 2)
            d.choose(win, None, chosen)

        sound = [None]

        def solvina_clicked(_b):
            if sound[0] and sound[0].poll() is None:     # (clicked again: from the start, not twice at once)
                sound[0].terminate()
            sound[0] = play(img)
            ask()

        def ask():
            d = Gtk.AlertDialog(message="Vydrhnout počítač SOLVINOU?", buttons=["Ne", "Ano, vydrhnout"], cancel_button=0, default_button=0,
                                detail="Koš se vysype a soubory z něj už nepůjdou vrátit.\nDokumenty, fotky a hesla zůstanou.")
            d.choose(win, None, lambda dd, r: dd.choose_finish(r) == 1 and start_clean(True))
        for name, w, hh, x, tip, act in (("jar.png", 238, 420, 165, "JAR: lehké umytí", lambda _b: start_clean(False)),
                                         ("solvina.png", 294, 420, 669, "SOLVINA: důkladné vydrhnutí", solvina_clicked)):
            b = Gtk.Button(child=pic(name, w, hh), tooltip_text=tip)
            b.add_css_class("vyrobek")
            b.set_cursor(Gdk.Cursor.new_from_name("pointer"))
            b.connect("clicked", act)
            buttons.append(b)
            fixed.put(b, x * k, (146 if name == "jar.png" else 164) * k)
        fixed.put(status, 44 * k, 812 * k)
        win.set_child(fixed)
        win.present()
    app = Gtk.Application(application_id="cz.sedivec.cistidla", flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
    app.connect("activate", start)
    app.run([])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--cli"]:
        deep = sys.argv[2:] == ["solvina"]
        print(result(deep, *clean(deep, print)))
    else:
        window()
