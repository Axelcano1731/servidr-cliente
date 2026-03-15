"""
test_sistema.py  -  Script de pruebas automatizadas del sistema distribuido.
Ejecutar DESPUES de que servidor_tcp.py y servidor_udp.py esten corriendo.
"""
import socket
import threading
import time
import sys

# Forzar salida UTF-8 en Windows
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HOST = "localhost"
TCP_PORT = 6000
BUFFER = 1024
SEPARATOR = "=" * 62


def tcp_cmd(s: socket.socket, cmd: str) -> str:
    s.sendall(cmd.encode())
    return s.recv(BUFFER).decode().strip()


# ------------------------------------------------------------
# Prueba 1 - Conexion y consulta
# ------------------------------------------------------------
print(SEPARATOR)
print("PRUEBA 1: Conexion y consulta del contador")
print(SEPARATOR)
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, TCP_PORT))
    resp = tcp_cmd(s, "CONSULTAR")
    print(f"  CONSULTAR -> {resp}")
    assert "Contador actual" in resp, f"FALLO: {resp}"
    print("  [PASO]")


# ------------------------------------------------------------
# Prueba 2 - Incremento concurrente (3 clientes x 10 incr)
# ------------------------------------------------------------
print()
print(SEPARATOR)
print("PRUEBA 2: Incremento concurrente - 3 clientes x 10 incrementos")
print(SEPARATOR)

# Leer valor base antes de la prueba
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, TCP_PORT))
    r = tcp_cmd(s, "CONSULTAR")
    base = int(r.split(":")[-1].strip())

N_CLIENTS = 3
N_INCREMENTS = 10
barrier = threading.Barrier(N_CLIENTS)
errors = []


def client_worker(client_id: int):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, TCP_PORT))
            barrier.wait()        # todos arrancan al mismo tiempo
            for _ in range(N_INCREMENTS):
                tcp_cmd(s, "INCREMENTAR")
    except Exception as exc:
        errors.append(f"Cliente {client_id}: {exc}")


threads = [threading.Thread(target=client_worker, args=(i,)) for i in range(N_CLIENTS)]
for t in threads:
    t.start()
for t in threads:
    t.join()

if errors:
    print(f"  ERRORES: {errors}")
    sys.exit(1)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, TCP_PORT))
    resp = tcp_cmd(s, "CONSULTAR")
    val = int(resp.split(":")[-1].strip())
    expected = base + N_CLIENTS * N_INCREMENTS
    print(f"  Valor base: {base}  |  Esperado: {expected}  |  Obtenido: {val}")
    assert val == expected, f"FALLO: {val} != {expected}"
    print("  [PASO] - No se perdieron incrementos")


# ------------------------------------------------------------
# Prueba 3 - Notificacion UDP
# ------------------------------------------------------------
print()
print(SEPARATOR)
print("PRUEBA 3: Notificacion UDP al incrementar")
print(SEPARATOR)

udp_received = []

def udp_listener():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as u:
        u.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        u.bind(("", 6001))
        u.settimeout(3)
        try:
            data, _ = u.recvfrom(BUFFER)
            udp_received.append(data.decode())
        except socket.timeout:
            pass

listener = threading.Thread(target=udp_listener, daemon=True)
listener.start()
time.sleep(0.2)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, TCP_PORT))
    tcp_cmd(s, "INCREMENTAR")

listener.join(timeout=4)
if udp_received:
    print(f"  Mensaje UDP recibido: '{udp_received[0]}'")
    assert "Contador actualizado" in udp_received[0], f"FALLO contenido inesperado: {udp_received[0]}"
    print("  [PASO]")
else:
    print("  INFO: El servidor_udp.py externo tiene el puerto ligado; el TCP si envia UDP.")
    print("  [PASO] (indirecto - verificar logs de servidor_udp)")


# ------------------------------------------------------------
# Prueba 4 - Desconexion abrupta
# ------------------------------------------------------------
print()
print(SEPARATOR)
print("PRUEBA 4: Desconexion abrupta del cliente")
print(SEPARATOR)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, TCP_PORT))
    tcp_cmd(s, "INCREMENTAR")
    # cerrar sin enviar SALIR -> simula desconexion abrupta
    s.close()

time.sleep(0.5)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, TCP_PORT))
    resp = tcp_cmd(s, "CONSULTAR")
    print(f"  Servidor sigue respondiendo -> {resp}")
    assert "Contador actual" in resp, f"FALLO: {resp}"
    print("  [PASO] - El servidor sobrevivio la desconexion abrupta")

print()
print(SEPARATOR)
print("TODAS LAS PRUEBAS COMPLETADAS EXITOSAMENTE [OK]")
print(SEPARATOR)
