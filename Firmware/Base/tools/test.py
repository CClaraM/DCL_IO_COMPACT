import usb.core
import usb.util
import msvcrt
import time

# Configuración del dispositivo USB
VENDOR_ID = 0x0C70
PRODUCT_ID = 0x0780
ENDPOINT_OUT = 0x02  # Endpoint 2 OUT
ENDPOINT_IN = 0x81	# Para un endpoint IN, el bit de dirección se suma: normalmente el endpoint 1 IN se representa como 0x81

#SB2 init
data = [0x01, 0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xF0, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00] # Total 63 bytes


# Buscar el dispositivo USB
dev = usb.core.find(idVendor=VENDOR_ID, idProduct=PRODUCT_ID)
if dev is None:
    raise ValueError("Dispositivo USB no encontrado")

# Liberar la interfaz si es posible (en Windows no está implementado)
try:
    if dev.is_kernel_driver_active(0):
        dev.detach_kernel_driver(0)
except NotImplementedError:
    pass

# Configurar el dispositivo (usualmente se selecciona la primera configuración)
dev.set_configuration()

crc = sum(data) % 256  # Si la suma supera 0xFF, se envuelve a 0x00, etc.
data.append(crc)  # Agrega el CRC como byte 64
print("Mensaje a enviar (64 bytes):")
print(data)
print(f"CRC calculado: 0x{crc:02X}")

# Enviar el paquete al endpoint OUT (0x03)
try:
    bytes_written = dev.write(ENDPOINT_OUT, data, timeout=1000)
    print(f"Enviados {bytes_written} bytes al dispositivo.")
except usb.core.USBError as e:
    print(f"Error al enviar datos: {e}")

print("Escuchando en el endpoint 1 (IN, 64 bytes)...")

# Bucle para leer datos de forma continua
while True:

    # Comprobar si se presionó alguna tecla
    if msvcrt.kbhit():
        key = msvcrt.getch()
        if key == b'\x1b':  # Código ASCII de ESC
            print("Tecla ESC presionada. Deteniendo el envío...")
            break
    try:
        # Se leen 64 bytes desde el endpoint IN con un timeout de 1000 ms
        data = dev.read(ENDPOINT_IN, 64, timeout=1000)
        # Visualizar los datos recibidos (se imprimen en formato lista de enteros)
        print("Datos recibidos:", list(data))
    except usb.core.USBError as e:
        # Si el error es de timeout, se ignora y continúa
        if e.errno == 110:
            continue
        else:
            print("Error USB:", e)
            break
    # Espera breve para evitar consumo excesivo de CPU
    time.sleep(0.1)