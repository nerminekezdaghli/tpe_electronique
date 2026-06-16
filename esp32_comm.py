"""
esp32_comm.py
-------------
Communication série entre le PC (Python) et la carte ESP32.
Le PC envoie des commandes JSON sur le port série.
L'ESP32 lit les commandes et contrôle les LEDs physiques.

Format des commandes envoyées à l'ESP32 (JSON + newline) :
  {"state":"RED",   "duration":5}
  {"state":"GREEN", "duration":30}
  {"state":"YELLOW","duration":3}
"""

import serial
import serial.tools.list_ports
import json
import time
import threading


class ESP32Comm:
    """
    Gère la connexion série avec l'ESP32.
    Thread-safe : les envois sont protégés par un verrou.
    """

    def __init__(self, port: str = "COM3", baudrate: int = 115200, enabled: bool = False):
        self.port = port
        self.baudrate = baudrate
        self.enabled = enabled
        self._serial: serial.Serial | None = None
        self._lock = threading.Lock()
        self._reader_thread: threading.Thread | None = None
        self._running = False

        if self.enabled:
            self._connect()

    # ------------------------------------------------------------------
    # Connexion
    # ------------------------------------------------------------------

    def _connect(self):
        """Tente d'ouvrir le port série vers l'ESP32."""
        try:
            self._serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1
            )
            time.sleep(2)  # Attendre le reset de l'ESP32 après connexion
            print(f"[ESP32] ✅ Connecté sur {self.port} à {self.baudrate} baud")
            self._start_reader()
        except serial.SerialException as e:
            print(f"[ESP32] ❌ Connexion impossible sur {self.port} : {e}")
            print(f"[ESP32] Ports disponibles : {self._list_ports()}")
            self.enabled = False

    def _list_ports(self) -> list[str]:
        """Retourne la liste des ports série disponibles."""
        return [p.device for p in serial.tools.list_ports.comports()]

    # ------------------------------------------------------------------
    # Lecture (réponses ESP32 → PC)
    # ------------------------------------------------------------------

    def _start_reader(self):
        """Lance un thread de lecture des ACK renvoyés par l'ESP32."""
        self._running = True
        self._reader_thread = threading.Thread(
            target=self._read_loop, daemon=True, name="esp32-reader"
        )
        self._reader_thread.start()

    def _read_loop(self):
        """Lit en continu les messages de l'ESP32 et les affiche."""
        while self._running and self._serial and self._serial.is_open:
            try:
                line = self._serial.readline().decode("utf-8", errors="ignore").strip()
                if line:
                    print(f"[ESP32 →] {line}")
            except Exception:
                break

    # ------------------------------------------------------------------
    # Envoi de commandes
    # ------------------------------------------------------------------

    def send_state(self, state: str, duration: int = 0):
        """
        Envoie l'état du feu à l'ESP32.

        Args:
            state    : "RED", "GREEN" ou "YELLOW"
            duration : durée en secondes (info pour l'ESP32, facultatif)
        """
        if not self.enabled or self._serial is None:
            # Mode simulation : juste afficher
            print(f"[ESP32-SIM] Commande : state={state}, duration={duration}s")
            return

        cmd = json.dumps({"state": state.upper(), "duration": duration}) + "\n"
        with self._lock:
            try:
                self._serial.write(cmd.encode("utf-8"))
                self._serial.flush()
                print(f"[ESP32 ←] Envoyé : {cmd.strip()}")
            except serial.SerialException as e:
                print(f"[ESP32] ⚠️ Erreur d'envoi : {e}")

    def send_raw(self, message: str):
        """Envoie une chaîne brute (debug / test)."""
        if self._serial and self._serial.is_open:
            with self._lock:
                self._serial.write((message + "\n").encode("utf-8"))
                self._serial.flush()

    # ------------------------------------------------------------------
    # Fermeture
    # ------------------------------------------------------------------

    def close(self):
        """Ferme proprement la connexion série."""
        self._running = False
        if self._serial and self._serial.is_open:
            self._serial.close()
            print("[ESP32] Port série fermé.")
