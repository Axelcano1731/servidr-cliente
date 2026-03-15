"""
servidor_tcp.py
---------------
Servidor TCP principal del sistema distribuido de monitoreo de contadores.

- Acepta múltiples clientes simultáneamente (un hilo por cliente).
- Mantiene un contador global protegido con threading.Lock.
- Comandos soportados: INCREMENTAR, CONSULTAR, SALIR.
- Al incrementar, notifica al servidor UDP mediante un datagrama.
"""

import os
import socket
import threading
import logging

# ── Configuración ──────────────────────────────────────────────────────────────
TCP_HOST = "0.0.0.0"
TCP_PORT = 6000
# En Docker Compose usa el nombre del servicio; localmente usa "192.168.1.9"
UDP_NOTIF_HOST = os.environ.get("UDP_HOST", "192.168.1.9")
UDP_NOTIF_PORT = 6001
BUFFER_SIZE = 1024

# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [TCP-Server] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Estado compartido ──────────────────────────────────────────────────────────
counter: int = 0
counter_lock = threading.Lock()


# ── Notificación UDP ───────────────────────────────────────────────────────────
def notify_udp(value: int) -> None:
    """Envía una notificación UDP cada vez que el contador cambia."""
    mensaje = f"Evento: Contador actualizado a: {value}"
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp_sock:
            udp_sock.sendto(mensaje.encode(), (UDP_NOTIF_HOST, UDP_NOTIF_PORT))
        log.info("Notificación UDP enviada → %s", mensaje)
    except Exception as exc:
        log.warning("No se pudo enviar notificación UDP: %s", exc)


# ── Hilo por cliente ───────────────────────────────────────────────────────────
def handle_client(conn: socket.socket, addr: tuple) -> None:
    """Atiende a un cliente: lee comandos y responde."""
    global counter
    log.info("Cliente conectado: %s:%d", *addr)
    try:
        with conn:
            while True:
                try:
                    data = conn.recv(BUFFER_SIZE)
                except (ConnectionResetError, OSError):
                    break

                if not data:          # cliente cerró la conexión limpiamente
                    break

                comando = data.decode().strip().upper()
                log.info("Comando recibido de %s:%d → %s", *addr, comando)

                if comando == "INCREMENTAR":
                    with counter_lock:
                        counter += 1
                        nuevo_valor = counter
                    respuesta = f"OK Contador incrementado. Nuevo valor: {nuevo_valor}"
                    notify_udp(nuevo_valor)

                elif comando == "CONSULTAR":
                    with counter_lock:
                        valor_actual = counter
                    respuesta = f"Contador actual: {valor_actual}"

                elif comando == "SALIR":
                    respuesta = "Hasta luego."
                    conn.sendall(respuesta.encode())
                    break

                else:
                    respuesta = "ERROR Comando no reconocido. Use INCREMENTAR, CONSULTAR o SALIR."

                conn.sendall(respuesta.encode())

    except Exception as exc:
        log.error("Error inesperado con cliente %s:%d → %s", *addr, exc)
    finally:
        log.info("Cliente desconectado: %s:%d", *addr)


# ── Main ───────────────────────────────────────────────────────────────────────
def main() -> None:
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((TCP_HOST, TCP_PORT))
    server_sock.listen()
    log.info("Servidor TCP escuchando en %s:%d", TCP_HOST, TCP_PORT)

    try:
        while True:
            conn, addr = server_sock.accept()
            hilo = threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True,
            )
            hilo.start()
            log.info("Hilos activos: %d", threading.active_count())
    except KeyboardInterrupt:
        log.info("Servidor detenido por el usuario.")
    finally:
        server_sock.close()


if __name__ == "__main__":
    main()
