#!/usr/bin/env python3
"""
Cliente UDP con verificación CRC y retransmisión.
Materia: Redes de Datos - Universidad de Pilar
Docente: Mariana Gil

Objetivo:
- Enviar mensajes al servidor.
- Calcular CRC y adjuntarlo al mensaje.
- Esperar respuesta (ACK/NACK).
- Retransmitir si hay error o timeout.
"""

import socket
import time

# ===================== CONFIGURACIÓN =====================
SERVER_HOST = "127.0.0.1"  # IP del servidor
SERVER_PORT = 50000        # Puerto del servidor
TIMEOUT_S = 1.0            # Tiempo máximo de espera (segundos)
MAX_RETRIES = 5            # Cantidad máxima de reintentos
# ==========================================================


# ------------------ FUNCIÓN CRC ------------------
def crc16_ccitt(data: bytes) -> int:
    """
    Calcula el CRC16-CCITT de los datos recibidos.
    Polinomio: 0x1021, Valor inicial: 0xFFFF
    """
    crc = 0xFFFF                     # valor inicial
    for byte in data:
        crc ^= (byte << 8)
        for _ in range(8):            # recorrer cada bit
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF             # mantener 16 bits
    return crc



# ------------------ ENVÍO CON RETRANSMISIÓN ------------------
def send_with_retries(sock, server_addr, seq, message):
    """
    Envía un mensaje con número de secuencia 'seq' y retransmite
    si no recibe un ACK en el tiempo establecido.
    """
    message_bytes = message.encode('utf-8')
    crc = crc16_ccitt(message_bytes)
    paquete = f"{seq}|{message}|{crc:04X}".encode('utf-8')

    for intento in range(1, MAX_RETRIES + 1):
        print(f"\n[Cliente] Enviando mensaje (intento {intento}) → {message}")
        sock.sendto(paquete, server_addr)

        try:
            respuesta, _ = sock.recvfrom(1024)
            respuesta = respuesta.decode('utf-8').strip()
            print(f"[Cliente] Respuesta del servidor: {respuesta}")

            if respuesta == f"ACK {seq}":
                print("[Cliente] ✅ Mensaje recibido correctamente.")
                return True  # éxito
            else:
                print("[Cliente] ❌ NACK recibido. Reintentando...")

        except socket.timeout:
            print("[Cliente] ⏱️ Timeout. Reintentando envío...")

    print("[Cliente] ❌ No se recibió ACK tras varios intentos.")
    return False  # fallo total


# ------------------ PROGRAMA PRINCIPAL ------------------
def main():
    print(f"[Cliente] Comunicándose con {SERVER_HOST}:{SERVER_PORT}")

    # Crear socket UDP y establecer timeout
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(TIMEOUT_S)

    seq = 0  # número de secuencia (0 o 1)
    server_addr = (SERVER_HOST, SERVER_PORT)

    while True:
        mensaje = input("\nIngrese mensaje (ENTER para salir): ")
        if not mensaje:
            print("[Cliente] Finalizando comunicación...")
            break

        exito = send_with_retries(sock, server_addr, seq, mensaje)

        if exito:
            seq = 1 - seq  # alternar 0 ↔ 1

    sock.close()


if __name__ == "__main__":
    main()