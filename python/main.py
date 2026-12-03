import time
from math import hypot

import matplotlib.pyplot as plt

from radar import desenhar_radar
from agrupamento import agrupar_pontos, polar_para_cartesiano

BAUD_RATE = 115200
DISTANCIA_MAXIMA = 400


def ler_dado(conexao):
    linha = conexao.readline().decode(errors="ignore").strip()

    if linha == "START_IDA":
        return "ida"
    if linha == "START_VOLTA":
        return "volta"

    try:
        angulo, distancia = map(int, linha.split(","))
    except ValueError:
        return None

    if not 15 <= angulo <= 165 or (angulo - 15) % 2:
        return None

    distancia = distancia / 10  # Arduino envia mm; os gráficos usam cm.
    if not 2 <= distancia <= DISTANCIA_MAXIMA:
        distancia = 0

    return angulo, distancia


def desenhar_mapa(ax, pontos, modo):
    ax.clear()

    if modo == "pontos":
        coordenadas = [polar_para_cartesiano(a, d) for a, d in pontos.items()]
        if coordenadas:
            xs, ys = zip(*coordenadas)
        else:
            xs, ys = [], []
        ax.scatter(xs, ys, color="tab:blue", s=28)
        ax.set_title("Gráfico de pontos")

    else:
        grupos = agrupar_pontos(pontos)

        # Todos os grupos usam a mesma cor, sem contador ou rótulos de objetos.
        for grupo in grupos:
            xs = [ponto[2] for ponto in grupo]
            ys = [ponto[3] for ponto in grupo]
            # Cada grupo é desenhado separadamente para não ligar objetos diferentes.
            ax.plot(xs, ys, "o-", color="tab:blue", markersize=5,
                    linewidth=1.5, label="_nolegend_")

        ax.set_title("Agrupamento de objetos")

    ax.scatter([0], [0], marker="x", color="black", s=100, linewidths=2, label="Sensor")
    ax.set_xlabel("Distância lateral (cm)")
    ax.set_ylabel("Distância à frente (cm)")
    ax.set_xlim(-DISTANCIA_MAXIMA, DISTANCIA_MAXIMA)
    ax.set_ylim(0, DISTANCIA_MAXIMA)
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True)
    ax.legend(loc="best")


def adicionar_leitura_mouse(figura, eixo, modo):
    """Mostra a distância do cursor até o sensor (origem do gráfico)."""
    texto = figura.text(
        0.5, 0.025,
        "Distância do cursor ao sensor: -- cm",
        ha="center", va="bottom", fontsize=10
    )

    def atualizar(evento):
        if evento.inaxes is not eixo or evento.xdata is None or evento.ydata is None:
            texto.set_text("Distância do cursor ao sensor: -- cm")
        elif modo == "radar":
            # No gráfico polar, ydata já representa o raio em centímetros.
            distancia = evento.ydata
            texto.set_text(f"Distância do cursor ao sensor: {distancia:.1f} cm")
        else:
            # Nos gráficos cartesianos, o sensor está na origem (0, 0).
            distancia = hypot(evento.xdata, evento.ydata)
            texto.set_text(f"Distância do cursor ao sensor: {distancia:.1f} cm")

        figura.canvas.draw_idle()

    figura.canvas.mpl_connect("motion_notify_event", atualizar)
    return texto


def executar(modo, porta):
    try:
        import serial
    except ImportError:
        print("Instale a biblioteca pyserial: pip install pyserial")
        return

    try:
        conexao = serial.Serial(porta, BAUD_RATE, timeout=0.05)
    except serial.SerialException as erro:
        print(f"Não foi possível conectar ao Arduino: {erro}")
        return

    time.sleep(2)
    figura = plt.figure()
    eixo = figura.add_subplot(111, projection="polar" if modo == "radar" else None)
    figura.subplots_adjust(bottom=0.16)
    adicionar_leitura_mouse(figura, eixo, modo)
    pontos = {}
    angulo_atual = 15
    try:
        while plt.fignum_exists(figura.number):
            dado = ler_dado(conexao)

            if dado == "ida":
                pontos.clear()
            elif dado not in (None, "volta"):
                angulo_atual, distancia = dado
                pontos[angulo_atual] = distancia

            validos = {a: d for a, d in pontos.items() if d > 0}

            if modo == "radar":
                desenhar_radar(eixo, validos, angulo_atual)
                # O radar continua usando radar.py, mas sem o rótulo lateral de distância.
                eixo.set_ylabel("")
            else:
                desenhar_mapa(eixo, validos, modo)

            # Oculta as coordenadas padrão exibidas pelo Matplotlib no canto inferior.
            # O valor da distância do cursor é mostrado pela nossa própria indicação.
            eixo.format_coord = lambda x, y: ""
            plt.pause(0.01)
    finally:
        conexao.close()
        plt.close(figura)


if __name__ == "__main__":
    # Abre a interface gráfica e entrega a ela a função que executa o scanner.
    from interface import iniciar

    iniciar(executar)
