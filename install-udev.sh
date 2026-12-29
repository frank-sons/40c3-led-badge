#!/bin/sh
# Linux: erlaubt den Zugriff aufs Badge (USB 0416:5020) ohne root. Fragt nach dem sudo-Passwort.
# Die Regel gibt allen lokalen Benutzern Zugriff auf genau dieses Geraet.
RULE='SUBSYSTEM=="usb", ATTRS{idVendor}=="0416", ATTRS{idProduct}=="5020", MODE="0666"
KERNEL=="hidraw*", ATTRS{idVendor}=="0416", ATTRS{idProduct}=="5020", MODE="0666"'
echo "$RULE" | sudo tee /etc/udev/rules.d/99-led-badge-44x11.rules >/dev/null &&
  sudo udevadm control --reload-rules &&
  sudo udevadm trigger &&
  echo "Fertig. Badge einmal ab- und wieder anstecken."
