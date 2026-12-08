#!/usr/bin/env bash
# Install Game Input Trail 0.2.0 on Pop!_OS 24.04 (recorder, viewer and the GameTrailLogger game mod).
# Run from this folder:   sudo bash install.sh        Undo with:   sudo bash uninstall.sh
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
TARGET_USER="${SUDO_USER:-}"
if [[ $EUID -ne 0 ]]; then echo "Run with sudo: sudo bash install.sh" >&2; exit 1; fi
if [[ -z "$TARGET_USER" || "$TARGET_USER" == "root" ]]; then
  echo "Run this with sudo from your own account, so it knows your home folder." >&2; exit 1
fi
USER_HOME="$(getent passwd "$TARGET_USER" | cut -d: -f6)"
GROUP="$(id -gn "$TARGET_USER")"

echo "==> Installing python3-evdev (reads input devices) and python3-tk (viewer)"
apt-get install -y python3-evdev python3-tk

echo "==> Looking for the game's save folder and install folder"
SAVE_DIR=""
GAME_DIR=""
for vdf in "$USER_HOME/.steam/debian-installation/steamapps/libraryfolders.vdf" \
           "$USER_HOME/.local/share/Steam/steamapps/libraryfolders.vdf"; do
  [[ -f "$vdf" ]] || continue
  while IFS= read -r lib; do
    for d in "$lib"/steamapps/compatdata/2643390/pfx/drive_c/users/steamuser/AppData/Local/STVoyager/Saved/SaveGames/*/; do
      [[ -d "$d" ]] && SAVE_DIR="${d%/}"
    done
    g="$lib/steamapps/common/Star Trek Voyager - Across the Unknown/STVoyager/Binaries/Win64"
    [[ -d "$g" ]] && GAME_DIR="$g"
  done < <(grep -oP '"path"\s+"\K[^"]+' "$vdf")
done
if [[ -n "$SAVE_DIR" ]]; then echo "   Saves: $SAVE_DIR"; else echo "   Saves not found (set SAVE_DIR in /etc/game-trail.conf later)"; fi
if [[ -n "$GAME_DIR" ]]; then echo "   Game:  $GAME_DIR"; else echo "   Game install folder not found (game events won't be recorded)"; fi
GAME_EVENT_LOG=""
[[ -n "$GAME_DIR" ]] && GAME_EVENT_LOG="$GAME_DIR/ue4ss/game-trail-events.log"

echo "==> GameTrailLogger mod (needs UE4SS installed in the game folder)"
MOD_OK=0
if [[ -n "$GAME_DIR" && -d "$GAME_DIR/ue4ss/Mods" ]]; then
  MODS="$GAME_DIR/ue4ss/Mods"
  install -d -o "$TARGET_USER" -g "$GROUP" "$MODS/GameTrailLogger/Scripts"
  install -m 644 -o "$TARGET_USER" -g "$GROUP" "$HERE/ue4ss-mod/GameTrailLogger/Scripts/main.lua" "$MODS/GameTrailLogger/Scripts/main.lua"
  TXT="$MODS/mods.txt"
  if [[ -f "$TXT" ]]; then
    cp -p "$TXT" "$TXT.before-game-trail"
    sed -i -e '/^GameTrailLogger *:/d' -e 's/^GameTrailProbe *: *1/GameTrailProbe : 0/' "$TXT"
    # add the logger above the built-in Keybinds block (UE4SS asks for Keybinds to stay last)
    if grep -q '^; Built-in keybinds' "$TXT"; then
      sed -i '/^; Built-in keybinds/i GameTrailLogger : 1' "$TXT"
    else
      echo "GameTrailLogger : 1" >> "$TXT"
    fi
    chown "$TARGET_USER:$GROUP" "$TXT"
  fi
  echo "   Installed to $MODS/GameTrailLogger (probe switched off)"
  MOD_OK=1
else
  echo "   UE4SS not found in the game folder; the mod was not installed. Input and saves are still recorded."
fi

echo "==> Settings file /etc/game-trail.conf"
sed -e "s|@SAVE_DIR@|$SAVE_DIR|" -e "s|@USER_HOME@|$USER_HOME|" -e "s|@GROUP@|$GROUP|" -e "s|@GAME_EVENT_LOG@|$GAME_EVENT_LOG|" \
    "$HERE/game-trail.conf" > /etc/game-trail.conf
chmod 644 /etc/game-trail.conf

echo "==> Archive /var/log/game-trail (readable by root and group $GROUP only) and anchors"
install -d -m 750 -o root -g "$GROUP" /var/log/game-trail
install -d -m 755 -o root -g root "$USER_HOME/game-trail-anchors"

echo "==> Recorder, viewer and app menu entry"
install -m 755 "$HERE/game-trail-recorder" /usr/local/sbin/game-trail-recorder
install -m 755 "$HERE/game-trail-view" /usr/local/bin/game-trail-view
install -m 644 "$HERE/game-trail.service" /etc/systemd/system/game-trail.service
install -m 644 "$HERE/game-trail.desktop" /usr/share/applications/game-trail.desktop
update-desktop-database /usr/share/applications 2>/dev/null || true

echo "==> Starting the recorder"
systemctl daemon-reload
systemctl enable --now game-trail.service
systemctl restart game-trail.service     # 0.3.0: an update must replace a recorder that is already running
sleep 2

echo "==> Checks"
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "   [PASS] $1"; else echo "   [FAIL] $1"; fail=1; fi; }
check "python3-evdev installed"            "python3 -c 'import evdev'"
check "recorder running"                   "systemctl is-active --quiet game-trail.service"
check "recorder starts at boot"            "systemctl is-enabled --quiet game-trail.service"
check "archive folder in place"            "test -d /var/log/game-trail"
check "viewer installed"                   "test -x /usr/local/bin/game-trail-view"
check "save folder found"                  "test -d '$SAVE_DIR'"
check "game mod installed and enabled"     "test $MOD_OK -eq 1 && grep -q '^GameTrailLogger : 1' '$GAME_DIR/ue4ss/Mods/mods.txt'"
echo "   Input devices the recorder can see:"
python3 - <<'EOF'
import evdev
from evdev import ecodes
for path in evdev.list_devices():
    d = evdev.InputDevice(path)
    keys = set(d.capabilities().get(ecodes.EV_KEY, []))
    kind = ("keyboard" if ecodes.KEY_A in keys and ecodes.KEY_Z in keys else "mouse" if ecodes.BTN_LEFT in keys
            else "gamepad" if ecodes.BTN_GAMEPAD in keys else None)
    if kind:
        print(f"     {kind:<9} {d.name}")
EOF

echo
if [[ $fail -eq 0 ]]; then
  echo "Done. Start the game: recording begins automatically. Scroll Lock pauses and resumes input recording."
  echo "Each session appears in 'Game Input Trail' (app menu) once the game closes."
else
  echo "Finished with problems; see [FAIL] above. Recorder log: journalctl -u game-trail.service"
fi
