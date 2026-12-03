from math import cos, hypot, radians, sin


def polar_para_cartesiano(angulo, distancia):
    angulo = radians(angulo)
    return distancia * cos(angulo), distancia * sin(angulo)


def agrupar_pontos(pontos, tolerancia=10):
    """Reúne leituras consecutivas que provavelmente pertencem ao mesmo objeto."""
    leituras = [
        (angulo, distancia, *polar_para_cartesiano(angulo, distancia))
        for angulo, distancia in sorted(pontos.items())
        if distancia > 0
    ]

    grupos = []
    for ponto in leituras:
        if not grupos:
            grupos.append([ponto])
            continue

        anterior = grupos[-1][-1]
        diferenca_angular = ponto[0] - anterior[0]
        distancia_media = (ponto[1] + anterior[1]) / 2
        separacao_maxima = (
            2 * distancia_media * sin(radians(diferenca_angular / 2))
            + tolerancia
        )
        separacao = hypot(ponto[2] - anterior[2], ponto[3] - anterior[3])

        # O motor avança 2° por leitura; aceitamos até uma leitura ausente.
        # A abertura de 15° é o campo de detecção do sensor, não o tamanho do objeto.
        if 0 < diferenca_angular <= 4 and separacao <= separacao_maxima:
            grupos[-1].append(ponto)
        else:
            grupos.append([ponto])

    return grupos

