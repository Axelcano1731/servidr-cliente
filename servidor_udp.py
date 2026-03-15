"""
servidor_udp.py
---------------
Servidor de notificaciones UDP del sistema distribuido.

- Escucha en el puerto 6001 (UDP).
- Cada vez que el servidor TCP incrementa el contador, recibe y muestra
  el mensaje: "Evento: Contador actualizado a: <valor>"
"""

import socket
import logging

# ── Configuración ──────────────────────────────────────────────────────────────
UDP_HOST = "0.0.0.0"
UDP_PORT = 6001
BUFFER_SIZE = 1024

# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [UDP-Server] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


# ── Main ───────────────────────────────────────────────────────────────────────
def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp_sock:
        udp_sock.bind((UDP_HOST, UDP_PORT))
        log.info("Servidor UDP escuchando en %s:%d", UDP_HOST, UDP_PORT)

        try:
            while True:
                data, addr = udp_sock.recvfrom(BUFFER_SIZE)
                mensaje = data.decode().strip()
                log.info("Notificación recibida de %s:%d → %s", *addr, mensaje)
                print(f"[NOTIFICACIÓN] {mensaje}", flush=True)
        except KeyboardInterrupt:
            log.info("Servidor UDP detenido por el usuario.")


if __name__ == "__main__":
    main()
