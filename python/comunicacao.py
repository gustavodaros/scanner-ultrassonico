#configurações do scanner
BAUD_RATE = 9600
ANGULO_MIN = 0
ANGULO_MAX = 180
PASSO = 2
DISTANCIA_MIN = 2
DISTANCIA_MAX = 400

def interpretar(linha): #retorna angulo/distancia ou invalido
    try:
        angulo, distancia = map(int, linha.strip().split(','))
    except (ValueError, AttributeError, TypeError):
        return None
    if not ANGULO_MIN <= angulo <= ANGULO_MAX:
        return None
    if (angulo - ANGULO_MIN) % PASSO or distancia < 0:
        return None
    if not DISTANCIA_MIN <= distancia <= DISTANCIA_MAX:
        distancia = 0
        return angulo, distancia

    def abrir_porta(porta): #porta usb
        import serial
        return serial.Serial(porta, BAUD_RATE, timeout = 0)