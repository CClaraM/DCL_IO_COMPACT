#!/usr/bin/env python3
import binascii

def pad_hex_string(hex_str):
    """Si la cadena hex es de longitud impar, le antepone un '0'."""
    if len(hex_str) % 2 != 0:
        return "0" + hex_str
    return hex_str

def reflect(data, width=8):
    """Invierte el orden de los bits en un entero de 'width' bits."""
    res = 0
    for i in range(width):
        if data & (1 << i):
            res |= 1 << (width - 1 - i)
    return res

def crc8(data, poly, init, refin, refout, xorout):
    """
    Calcula un CRC-8 configurable sobre 'data' (iterable de bytes).
      poly   = polinomio (por ejemplo, 0x07 para CRC-8/ROHC)
      init   = valor inicial (0..255)
      refin  = True si se refleja cada byte de entrada
      refout = True si se refleja el CRC final
      xorout = valor a aplicar mediante XOR al final
    """
    crc = init
    for b in data:
        if refin:
            b = reflect(b, 8)
        crc ^= b
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) & 0xFF) ^ poly
            else:
                crc = (crc << 1) & 0xFF
    if refout:
        crc = reflect(crc, 8)
    return crc ^ xorout

def main():
    # Definición de las cadenas de prueba (hex strings) correspondientes a 63 bytes sin el CRC
    chain1_hex = pad_hex_string("0200110000000000000000000000000043002ca800000000000000000000000000000000000000000000000000000000000000")
    chain2_hex = pad_hex_string("02001600000000000000000000000000430028ac000000000000000000000000000000000000000000000000000000000000000")
    chain3_hex = pad_hex_string("02003400000000000000000000000000430020b000000000000000000000000000000000000000000000000000000000000000")
    expected1 = 0x05
    expected2 = 0xD6
    expected3 = 0xED

    # Convertir cada cadena a un arreglo de bytes y tomar sólo los primeros 63 bytes
    data1 = bytearray(binascii.unhexlify(chain1_hex))[:63]
    data2 = bytearray(binascii.unhexlify(chain2_hex))[:63]
    data3 = bytearray(binascii.unhexlify(chain3_hex))[:63]

    print("Cadenas de prueba (63 bytes sin CRC):")
    print("Cadena 1:", data1.hex())
    print("Cadena 2:", data2.hex())
    print("Cadena 3:", data3.hex())
    print("CRC esperados: 0x05, 0xD6, 0xED")
    
    solutions = []
    total_iterations = 0
    # Iterar sobre todas las 128 posibles combinaciones de polinomios (polinomio de 8 bits con MSB = 1)
    for poly in range(0x80, 0x100):
        for init in range(256):
            for xorout in range(256):
                for refin in [True, False]:
                    for refout in [True, False]:
                        total_iterations += 1
                        crc1 = crc8(data1, poly, init, refin, refout, xorout)
                        crc2 = crc8(data2, poly, init, refin, refout, xorout)
                        crc3 = crc8(data3, poly, init, refin, refout, xorout)
                        if crc1 == expected1 and crc2 == expected2 and crc3 == expected3:
                            solutions.append({
                                'poly': poly,
                                'init': init,
                                'refin': refin,
                                'refout': refout,
                                'xorout': xorout
                            })
    print(f"Total de iteraciones: {total_iterations}")
    if solutions:
        print("Soluciones encontradas:")
        for sol in solutions:
            print(f"Polinomio = 0x{sol['poly']:02X}, Init = 0x{sol['init']:02X}, Refin = {sol['refin']}, Refout = {sol['refout']}, Xorout = 0x{sol['xorout']:02X}")
    else:
        print("No se encontró ninguna solución.")

if __name__ == '__main__':
    main()