import tkinter as tk
from tkinter import messagebox


def iniciar(executar_funcao):
    janela = tk.Tk()
    janela.title("Scanner Ultrassônico")
    janela.geometry("380x430")
    janela.resizable(False, False)

    modo = tk.StringVar(value="radar")
    origem = tk.StringVar(value="simulador")
    porta = tk.StringVar(value="COM3")

    tk.Label(janela, text="SCANNER ULTRASSÔNICO", font=("Arial", 16, "bold")).pack(pady=15)

    tk.Label(janela, text="Escolha o gráfico:").pack(anchor="w", padx=25)
    for valor, texto in [
        ("radar", "Radar 180°"),
        ("pontos", "Gráfico de pontos"),
        ("grupos", "Agrupamento de objetos")
    ]:
        tk.Radiobutton(janela, text=texto, variable=modo, value=valor).pack(anchor="w", padx=35)

    tk.Label(janela, text="Origem dos dados:").pack(anchor="w", padx=25, pady=(15, 0))

    campo_porta = tk.Entry(janela, textvariable=porta, width=12)

    def atualizar_porta():
        campo_porta.config(state="normal" if origem.get() == "arduino" else "disabled")

    tk.Radiobutton(
        janela, text="Arduino", variable=origem, value="arduino",
        command=atualizar_porta
    ).pack(anchor="w", padx=35)
    tk.Radiobutton(
        janela, text="Testar sem Arduino", variable=origem, value="simulador",
        command=atualizar_porta
    ).pack(anchor="w", padx=35)

    tk.Label(janela, text="Porta serial:").pack(anchor="w", padx=35, pady=(8, 0))
    campo_porta.pack(anchor="w", padx=35)
    atualizar_porta()

    def iniciar_scanner():
        if origem.get() == "simulador":
            try:
                import teste
                teste.ArduinoSimulado.obstaculos = teste.ArduinoSimulado.criar_obstaculos()
                teste.instalar_serial_simulada()
                porta_escolhida = "SIMULADO"
            except Exception as erro:
                messagebox.showerror("Erro no simulador", str(erro))
                return
        else:
            porta_escolhida = porta.get().strip() or "COM3"

        janela.withdraw()
        try:
            executar_funcao(modo.get(), porta_escolhida)
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))
        finally:
            janela.destroy()

    tk.Button(janela, text="Iniciar", command=iniciar_scanner).pack(pady=22)

    janela.mainloop()


if __name__ == "__main__":
    import main
    iniciar(main.executar)
