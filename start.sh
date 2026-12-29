#!/bin/sh
# Richtet beim ersten Start alles im Ordner ein und startet die Badge-UI.
# ./start.sh              UI oeffnen
# ./start.sh --no-browser  nur Server
cd "$(dirname "$0")" || exit 1

case "$(uname -s)" in
  Linux)  USB_PKG=pyusb;  USB_MOD=usb.core ;;
  *)      USB_PKG=hidapi; USB_MOD=hid ;;
esac
check="import PIL, $USB_MOD"

# Upload-Tool von FOSSASIA (GPL-2.0) gehoert nicht zu diesem Repo und wird hier nachgeladen.
if [ ! -f vendor/badge/led-badge-11x44.py ]; then
  command -v git >/dev/null || { echo "git fehlt. Alternativ https://github.com/fossasia/led-name-badge-ls32 nach vendor/badge entpacken."; exit 1; }
  echo "Lade das FOSSASIA-Upload-Tool nach vendor/badge ..."
  mkdir -p vendor && git clone -q https://github.com/fossasia/led-name-badge-ls32 vendor/badge \
    || { echo "Download fehlgeschlagen. Internet?"; exit 1; }
fi

if ! .venv/bin/python -c "$check" 2>/dev/null; then
  command -v python3 >/dev/null || { echo "python3 fehlt. Debian/Ubuntu: sudo apt install python3 python3-venv"; exit 1; }
  echo "Erster Start: richte Python-Umgebung ein (braucht einmal Internet) ..."
  python3 -m venv --clear .venv || { echo "venv fehlt. Debian/Ubuntu: sudo apt install python3-venv"; exit 1; }
  .venv/bin/pip install -q pillow "$USB_PKG" || { echo "Installation fehlgeschlagen. Internet?"; exit 1; }
  .venv/bin/python -c "$check" || exit 1
fi

if [ "$(uname -s)" = Linux ] && [ ! -e /etc/udev/rules.d/99-led-badge-44x11.rules ]; then
  echo
  echo "Hinweis: Fuer den USB-Zugriff ohne root einmalig ausfuehren:  ./install-udev.sh"
  echo "         (danach das Badge neu anstecken)"
  echo
fi

exec .venv/bin/python ui.py "$@"
