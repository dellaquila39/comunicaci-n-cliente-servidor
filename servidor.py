#!/usr/bin/env python3
"""
Servidor UDP con verificación CRC y simulación de errores.
"""

import socket
import random

# ===================== CONFIGURACIÓN =====================
HOST = "127.0.0.1"   # Dirección IP local
PORT = 50000         # Puerto de escucha del servidor
ERROR_PROB = 0.2     # Probabilidad de error (20%)
# ==========================================================


# ------------------ FUNCIÓN CRC ------------------
def crc16_ccitt(data: bytes) -> int:
    """
    Calcula el CRC16-CCITT de los datos recibidos.
    Polinomio: 0x1021, Valor inicial: 0xFFFF
    """
    crc = 0xFFFF
    for byte in data:
        crc ^= (byte << 8)
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF
    return crc


# ------------------ SIMULACIÓN DE ERRORES ------------------
def maybe_corrupt(data: bytes, p: float) -> bytes:
    """
    Con probabilidad p, altera un bit aleatorio del mensaje.
    """
    if random.random() < p:
        byte_list = list(data)
        pos = random.randint(0, len(byte_list) - 1)
        bit = 1 << random.randint(0, 7)
        byte_list[pos] ^= bit
        print("[Servidor] ⚠️ Simulando error en el mensaje")
        return bytes(byte_list)
    return data


# ------------------ PROGRAMA PRINCIPAL ------------------
def main():
    print(f"[Servidor] Escuchando en {HOST}:{PORT}")

    # Crear socket UDP
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT))

    while True:
        data, addr = sock.recvfrom(1024)
        data = maybe_corrupt(data, ERROR_PROB)  # Simular error

        try:
            recibido = data.decode('utf-8').strip()
            seq_str, mensaje, crc_recibido_hex = recibido.split('|')
            seq = int(seq_str)
            crc_recibido = int(crc_recibido_hex, 16)
        except Exception:
            print("[Servidor] ❌ Error al decodificar mensaje")
            continue

        print(f"\n[Servidor] Mensaje recibido de {addr}")
        print(f"  Secuencia: {seq}")
        print(f"  Contenido: {mensaje}")
        print(f"  CRC recibido: {crc_recibido_hex}")

        # Verificar CRC
        crc_calculado = crc16_ccitt(mensaje.encode('utf-8'))
        print(f"  CRC calculado: {crc_calculado:04X}")

        if crc_calculado == crc_recibido:
            print("[Servidor] ✅ CRC correcto. Enviando ACK.")
            respuesta = f"ACK {seq}"
        else:
            print("[Servidor] ❌ CRC incorrecto. Enviando NACK.")
            respuesta = f"NACK {seq}"

        sock.sendto(respuesta.encode('utf-8'), addr)


if __name__ == "__main__":
    main()
