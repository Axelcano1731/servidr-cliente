# Sistema Distribuido de Monitoreo de Contadores

Este proyecto cuenta con una arquitectura de servidor primario (TCP) y un servidor de notificaciones (UDP) que se comunican para mantener en sincronía a un contador. Está diseñado para aceptar que múltiples clientes (vía TCP) modifiquen información a la vez sin producir fallas por concurrencia.

## Requisitos previos: Configurar y Arrancar Docker

Para que los servidores puedan ejecutarse correctamente, es un requerimiento esencial que **Docker Desktop** se esté ejecutando en tu sistema antes de lanzar los comandos. 

### Pasos para iniciar el sistema:

1. **Abre tu menú de inicio de Windows** y busca la aplicación **Docker Desktop**.
2. Ábrela y espera unos segundos en la pantalla principal. Abajo a la izquierda verás que dice *"Engine starting"* (en amarillo) hasta que cargue completamente y cambie a **"Engine running"** con un indicador de color verde.
3. Una vez garantices que Docker Desktop está corriendo correctamente, regresa a la terminal de VS Code y dentro de la carpeta raíz del proyecto, ejecuta este comando para compilar y levantar los contenedores:

```bash
docker-compose up -d --build
```
    
4. Una vez listos los servidores en Docker, puedes abrir una o varias terminales nuevas para interactuar usando el cliente:

```bash
python cliente_tcp.py
```
 *(Si te pide la IP al ejecutar esto, puedes dejarla en blanco dándole 'Enter' para conectarte a 192.168.1.9, o teclear manualmente la IP que defina a tu máquina actualmente)*.

### ¿Cómo ver que los servidores están corriendo correctamete?

**Opción 1: Interfaz gráfica (Más fácil)**
Abre la aplicación **Docker Desktop**. Si vas a la pestaña *"Containers"* (a la izquierda), verás un grupo llamado `servidodr-cliente`. Si le das clic para expandirlo, verás tus dos servidores (`servidor_tcp` y `servidor_udp`) corriendo en color verde. Puedes darle clic a cualquiera de los dos y luego a la pestaña *"Logs"* para ver los mensajes internos que imprimen los servidores (Ejemplo: *"Servidor TCP escuchando en 0.0.0.0:6000"*, etc.).
