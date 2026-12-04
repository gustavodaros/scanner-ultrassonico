import matplotlib.pyplot as plt
from python.comunicacao import abrir_porta, interpretar
from radar import desenhar_radar

def iniciar(porta):
    serial = abrir_porta(porta)
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='polar')
    pontos = {}
    while plt.fignum_exists(fig.number):
        dado = interpretar(serial.readline().decode(errors='ignore'))
        if dado:
            angulo, distancia = dado
            pontos[angulo] = distancia
            desenhar_radar(ax, pontos, angulo)
        plt.pause(0.01)