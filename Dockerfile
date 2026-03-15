# Imagen base ligera de Python 3.11
FROM python:3.11-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiar los scripts al contenedor
COPY servidor_tcp.py .
COPY servidor_udp.py .
COPY cliente_tcp.py .

# Exponer puertos (TCP: 6000 / UDP: 6001)
EXPOSE 6000
EXPOSE 6001/udp
