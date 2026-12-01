#!/usr/bin/env python3
import binascii

def calculate_subsum(hex_str, start, end):
    """
    Convierte la cadena hexadecimal a bytes, extrae desde 'start' hasta 'end'
    (inclusive) y retorna la suma de esos bytes módulo 256.
    """
    # Asegurarse de que la cadena tenga longitud par
    if len(hex_str) % 2 != 0:
        hex_str = "0" + hex_str
    data = bytearray(binascii.unhexlify(hex_str))
    subset = data[start:end+1]  # end inclusive
    s = sum(subset) % 256
    return s, subset

# Ejemplo: Supongamos que chain1 es el mensaje de inputs (63 bytes sin el CRC)
chain1_hex = "02001100000000000000000000000000430020b000000000000000000000000000000000000000000000000000000000000000"
# Calculamos la suma módulo 256 desde el byte 14 hasta el 62
# Recordando que el índice 0 es el primer byte.
crc_sub, subdata = calculate_subsum(chain1_hex, 14, 62)
print("Datos desde byte 14 hasta 62:", subdata.hex())
print("CRC calculado sobre ese subconjunto (suma mod 256): 0x{:02X}".format(crc_sub))