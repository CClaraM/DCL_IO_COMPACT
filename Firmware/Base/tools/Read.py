import usb.core
import usb.util
import msvcrt
import time

# Configuración del dispositivo USB
VENDOR_ID = 0x0C70
PRODUCT_ID = 0x0780
# Para un endpoint IN, el bit de dirección se suma: normalmente el endpoint 1 IN se representa como 0x81
ENDPOINT_IN = 0x81  

# Buscar el dispositivo USB
dev = usb.core.find(idVendor=VENDOR_ID, idProduct=PRODUCT_ID)
if dev is None:
    raise ValueError("Dispositivo USB no encontrado")

# Intentar liberar la interfaz si está en uso (capturamos NotImplementedError en Windows)
try:
    if dev.is_kernel_driver_active(0):
        dev.detach_kernel_driver(0)
except NotImplementedError:
    pass

# Configurar el dispositivo (se selecciona la primera configuración disponible)
dev.set_configuration()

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