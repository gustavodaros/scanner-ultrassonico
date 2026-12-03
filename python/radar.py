#atualiza o radar/gráfico
from math import radians
from comunicao import DISTANCIA_MAX

def configurar(ax, titulo = 'Radar 180º'): #pontos:angulos(graus) e distancia(cm)/angulo: posicao atual do sensor
    ax.set_title(titulo, pad = 20)
    ax.set_theta_zero_location('E')
    ax.set_theta_direction(1)
    ax.set_thetamin(0)
    ax.set_thetamax(180)
    ax.set_thetagrids(range(0, 181, 30))
    ax.set_ylim(0, DISTANCIA_MAX)
    ax.set_yticks(range(100, DISTANCIA_MAX + 1, 100))
    ax.set_ylabel('Distância (cm)', labelpad = 25)
    ax.set_facecolor('#102018')
    ax.grid(color='#47865', alpha=0.65)

    def desenhar_radar(ax, pontos, angulo):
        if not hasattr(ax, '_scanner_radar') or not ax.lines:
            configurar(ax)
            marcas, = ax.plot(
                [], [], 'o',
                color = '#50ed83',
                markersize = 3
            )
            varredura, = ax.plot(
                [], [], 
                color = '#50ed83',
                linewidth = 2
            )
            ax._scanner_radar = marcas, varredura
        marcas, varredura = ax._scanner_radar
        marcas.set_data(
            [radians(a) for a in pontos],
            list(pontos.values())
        )
        theta = radians(angulo)
        varredura.set_data(
            [theta, theta],
            [0, DISTANCIA_MAX]
        )