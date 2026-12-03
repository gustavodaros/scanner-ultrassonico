"""Simula o Arduino do radar para testar o main.py sem hardware."""

import random
import sys
import time
import types
from math import atan2, cos, degrees, radians, sin, sqrt

import main


class ArduinoSimulado:
    """Imita os dados seriais enviados pelo scanner.ino."""

    # A cena é criada uma vez e permanece igual durante todas as varreduras.
    obstaculos = []
    ABERTURA_SENSOR = 15  # graus, abertura total aproximada do cone

    def __init__(self, *args, **kwargs):
        self.linhas = self._gerar_leituras()
        self.fechado = False

    @classmethod
    def criar_obstaculos(cls):
        """Cria de 3 a 5 objetos em posições aleatórias, sem sobreposição."""
        quantidade = random.randint(3, 5)
        obstaculos = []

        for _ in range(quantidade):
            for _tentativa in range(2000):
                distancia = random.uniform(75, 340)  # cm até o centro
                raio = random.uniform(5, 12)         # tamanho aproximado
                meia_largura = degrees(atan2(raio, distancia))
                meia_abertura = cls.ABERTURA_SENSOR / 2 + meia_largura
                centro = random.uniform(15 + meia_abertura, 165 - meia_abertura)

                # Mantém um pequeno espaço entre os objetos para que o
                # agrupamento consiga identificá-los separadamente.
                separado = all(
                    abs(centro - outro[0])
                    > meia_abertura + (cls.ABERTURA_SENSOR / 2 + outro[3]) + 7
                    for outro in obstaculos
                )

                if separado:
                    obstaculos.append((centro, distancia, raio, meia_largura))
                    break
            else:
                # Em uma tentativa muito improvável de não encontrar espaço,
                # encerra a criação sem travar o simulador.
                break

        return sorted(obstaculos, key=lambda objeto: objeto[0])

    def _distancia(self, angulo):
        """Retorna a distância em mm; zero significa que não houve eco."""
        leituras = []
        meia_cone = self.ABERTURA_SENSOR / 2

        for centro, distancia, raio, meia_largura in self.obstaculos:
            diferenca = abs(angulo - centro)
            limite = meia_cone + meia_largura

            if diferenca > limite:
                continue

            # Dentro da largura angular do objeto, aproxima a leitura pela
            # superfície de uma forma circular. Na borda do cone, aproxima
            # a distância até a lateral do objeto.
            if diferenca <= meia_largura:
                delta = radians(diferenca)
                lateral = distancia * sin(delta)
                parte_interna = max(0, raio**2 - lateral**2)
                distancia_cm = distancia * cos(delta) - sqrt(parte_interna)
            else:
                proporcao = (diferenca - meia_largura) / meia_cone
                distancia_cm = distancia - raio + proporcao * raio

            # Pequena variação para simular ruído de medição do ultrassom.
            distancia_cm += random.uniform(-1.0, 1.0)
            leituras.append(distancia_cm)

        if not leituras:
            return 0

        return int(min(leituras) * 10)  # o Arduino real envia milímetros

    def _gerar_leituras(self):
        while True:
            yield b"START_IDA\n"
            for angulo in range(15, 166, 2):
                yield f"{angulo},{self._distancia(angulo)}\n".encode()

            yield b"START_VOLTA\n"
            for angulo in range(165, 14, -2):
                yield f"{angulo},{self._distancia(angulo)}\n".encode()

    def readline(self):
        if self.fechado:
            return b""

        # Intervalo próximo ao tempo de uma leitura do Arduino real.
        time.sleep(0.05)
        return next(self.linhas)

    def close(self):
        self.fechado = True


class ErroSerialSimulado(Exception):
    pass


def instalar_serial_simulada():
    """Faz o main.py receber o Arduino simulado no lugar da porta USB."""
    modulo_serial = types.ModuleType("serial")
    modulo_serial.Serial = ArduinoSimulado
    modulo_serial.SerialException = ErroSerialSimulado
    sys.modules["serial"] = modulo_serial


def main_teste():
    opcoes = {"1": "radar", "2": "pontos", "3": "grupos"}

    print("\nSCANNER ULTRASSÔNICO - MODO DE TESTE")
    print("1 - Radar 180°")
    print("2 - Gráfico de pontos")
    print("3 - Agrupamento de objetos")

    escolha = input("Escolha uma opção: ").strip()
    if escolha not in opcoes:
        print("Opção inválida.")
        return

    # Sorteia uma cena nova a cada execução. Os objetos não mudam de lugar
    # durante a ida e a volta, como aconteceria em um ambiente real.
    ArduinoSimulado.obstaculos = ArduinoSimulado.criar_obstaculos()

    print(f"\nObjetos criados nesta simulação: {len(ArduinoSimulado.obstaculos)}")
    for numero, (angulo, distancia, raio, _) in enumerate(ArduinoSimulado.obstaculos, 1):
        print(
            f"Objeto {numero}: ângulo {angulo:.1f}°, "
            f"distância aproximada {distancia - raio:.0f} cm"
        )

    instalar_serial_simulada()
    print("\nArduino simulado conectado. Feche a janela do gráfico para encerrar.")
    main.executar(opcoes[escolha], "SIMULADO")


if __name__ == "__main__":
    main_teste()
