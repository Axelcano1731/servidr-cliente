"""
cliente_tcp.py
--------------
Cliente TCP del sistema distribuido de monitoreo de contadores.

- Se conecta al servidor TCP (host y puerto configurables).
- Permite enviar comandos desde la consola: INCREMENTAR, CONSULTAR, SALIR.
- Muestra las respuestas del servidor.
- Maneja desconexiones abruptas de forma controlada.
"""

import socket
import sys
import logging

# ── Configuración por defecto ──────────────────────────────────────────────────
DEFAULT_HOST = "localhost"
DEFAULT_PORT = 6000
BUFFER_SIZE = 1024

# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [TCP-Client] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


# ── Funciones auxiliares ───────────────────────────────────────────────────────
def get_connection_params() -> tuple[str, int]:
    """Obtiene host y puerto desde argumentos de línea de comandos o por input."""
    if len(sys.argv) == 3:
        host = sys.argv[1]
        try:
            port = int(sys.argv[2])
        except ValueError:
            print("Error: el puerto debe ser un número entero.")
            sys.exit(1)
        return host, port

    print("=" * 50)
    print("  Sistema Distribuido - Cliente TCP")
    print("=" * 50)
    host = input(f"Host del servidor [{DEFAULT_HOST}]: ").strip() or DEFAULT_HOST
    puerto_str = input(f"Puerto del servidor [{DEFAULT_PORT}]: ").strip()
    try:
        port = int(puerto_str) if puerto_str else DEFAULT_PORT
    except ValueError:
        print("Puerto inválido. Usando el puerto por defecto.")
        port = DEFAULT_PORT
    return host, port


def mostrar_ayuda() -> None:
    print("\nComandos disponibles:")
    print("  INCREMENTAR  → Incrementa el contador global")
    print("  CONSULTAR    → Consulta el valor actual del contador")
    print("  SALIR        → Desconectarse del servidor")
    print()


# ── Main ───────────────────────────────────────────────────────────────────────
def main() -> None:
    host, port = get_connection_params()

    log.info("Conectando a %s:%d ...", host, port)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.connect((host, port))
            log.info("Conexión establecida con %s:%d", host, port)
            print(f"\n✔  Conectado al servidor {host}:{port}")
            mostrar_ayuda()

            while True:
                try:
                    comando = input("Ingrese comando > ").strip()
                except (EOFError, KeyboardInterrupt):
                    # El usuario interrumpió la sesión (Ctrl+C o Ctrl+D)
                    print("\nSesión interrumpida por el usuario.")
                    break

                if not comando:
                    continue

                # ── Enviar comando al servidor ──────────────────────────────
                try:
                    sock.sendall(comando.encode())
                except (BrokenPipeError, OSError) as exc:
                    log.error("No se pudo enviar el comando: %s", exc)
                    print("✘  Conexión perdida con el servidor.")
                    break

                # ── Recibir respuesta ───────────────────────────────────────
                try:
                    respuesta = sock.recv(BUFFER_SIZE)
                except (ConnectionResetError, OSError) as exc:
                    log.error("Error al recibir respuesta: %s", exc)
                    print("✘  El servidor cerró la conexión inesperadamente.")
                    break

                if not respuesta:
                    print("✘  El servidor cerró la conexión.")
                    break

                mensaje = respuesta.decode().strip()
                print(f"  Servidor → {mensaje}")

                if comando.upper() == "SALIR":
                    print("Desconectado del servidor.")
                    break

    except ConnectionRefusedError:
        log.error("No se pudo conectar a %s:%d. ¿Está el servidor en ejecución?", host, port)
        print(f"✘  Conexión rechazada. Verifique que el servidor esté corriendo en {host}:{port}.")
        sys.exit(1)
    except Exception as exc:
        log.error("Error inesperado: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
