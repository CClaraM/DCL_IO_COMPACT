#!/usr/bin/env python3

def compute_new_crc(message, prev_crc):
    """
    Suma todos los bytes del mensaje desde el índice 0 hasta el 62 (excluyendo el CRC en el índice 63),
    calcula S = (suma mod 256), y luego retorna newCRC = (S - prev_crc) mod 256.
    """
    S = sum(message[0:63]) % 256
    new_crc = (S - prev_crc) % 256
    return S, new_crc

def main():
    # Define 5 mensajes de 64 bytes cada uno.
    # Debes ajustar los valores de cada mensaje según tus pruebas.
    # Ejemplo (los valores de los bytes se deben ingresar según la notación que usas):
    messages = [
        # Cadena 1: Ejemplo: [0x02, 0x00, 0xB3, ... hasta 64 bytes, CRC en índice 63 = 0x00]
        [0x02, 0x00, 0x00] + [0x00]*61,  
        # Cadena 2: [0x02, 0x00, 0xB4, ... CRC = 0xB6]
        [0x02, 0x00, 0x01] + [0x00]*61,
        # Cadena 3: [0x02, 0x00, 0xB5, ... CRC = 0x01]
        [0x02, 0x00, 0x02] + [0x00]*61,
        # Cadena 4: [0x02, 0x00, 0xB6, ... CRC = 0xB5]
        [0x02, 0x00, 0x03] + [0x00]*61,
        # Cadena 5: [0x02, 0x00, 0xB7, ... CRC = 0x00]
        [0x02, 0x00, 0x04] + [0x00]*61,
    ]
    # Forzamos el CRC recibido (último byte) según los valores experimentales:
    expected_crc = [0x00, 0x01, 0x01, 0x00, 0x06]
    for i in range(len(messages)):
        # Nos aseguramos de que cada mensaje tenga 64 bytes:
        if len(messages[i]) != 64:
            print(f"Error: la cadena {i+1} no tiene 64 bytes.")
            return
        messages[i][-1] = expected_crc[i]
    
    print("Procesando 5 cadenas con newCRC = (S - CRC_anterior) mod 256")
    prev_crc = 0
    for i, msg in enumerate(messages):
        S, new_crc = compute_new_crc(msg, prev_crc)
        print(f"\nCadena {i+1}:")
        print(f"  S (suma de bytes 0-62) mod 256 = 0x{S:02X}")
        print(f"  CRC anterior                = 0x{prev_crc:02X}")
        print(f"  CRC calculado               = 0x{new_crc:02X}")
        print(f"  CRC recibido (byte 63)      = 0x{msg[-1]:02X}")
        if new_crc == msg[-1]:
            print("  → Coincide.")
        else:
            print("  → NO coincide.")
        prev_crc = new_crc  # Se utiliza para el siguiente mensaje

if __name__ == '__main__':
    main()