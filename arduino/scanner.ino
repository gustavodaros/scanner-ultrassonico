#include <Servo.h>

// Definição dos pinos digitais utilizados
const int trigPin = 7;
const int echoPin = 6;
const int servoPin = 13;

// --- PARÂMETROS DE CALIBRAÇÃO ---
// Velocidade do som a ~25 °C: 346,4 m/s = 0.3464 mm/us
const float VELOCIDADE_SOM_MM_US = 0.3464;

// Fator de ajuste fino (meça 500 mm reais; se ler 510 mm, use 500.0 / 510.0)
const float FATOR_CALIBRACAO = 1.00;

// Distância (em mm) entre o eixo de rotação do servo e a face frontal do sensor
const int OFFSET_SENSOR_MM = 0;

Servo meuServo;

void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  
  Serial.begin(115200); // Baud rate mais rápido para evitar gargalo de dados
  meuServo.attach(servoPin);
  
  // Posiciona no ângulo inicial e aguarda estabilizar antes de começar
  meuServo.write(15);
  delay(500);
}

void loop() {
  // Varredura de ida: 15° a 165°
  Serial.println("START_IDA");
  for (int angulo = 15; angulo <= 165; angulo += 2) {
    executarPasso(angulo);
  }

  // Varredura de volta: 165° a 15°
  Serial.println("START_VOLTA");
  for (int angulo = 165; angulo >= 15; angulo -= 2) {
    executarPasso(angulo);
  }
}

void executarPasso(int angulo) {
  meuServo.write(angulo);
  delay(45); // Tempo para o servo atingir o ângulo e parar de vibrar

  int distanciaMM = medirDistanciaFiltrada();

  Serial.print(angulo);
  Serial.print(",");
  Serial.println(distanciaMM);
}

// Faz 3 leituras e retorna a mediana para eliminar picos e ecos falsos
int medirDistanciaFiltrada() {
  int leituras[3];

  for (int i = 0; i < 3; i++) {
    leituras[i] = medirDistanciaUnica();
    delay(15); // Intervalo mínimo para dissipar ecos anteriores
  }

  // Ordena as 3 leituras (Bubble Sort simples)
  for (int i = 0; i < 2; i++) {
    for (int j = i + 1; j < 3; j++) {
      if (leituras[i] > leituras[j]) {
        int temp = leituras[i];
        leituras[i] = leituras[j];
        leituras[j] = temp;
      }
    }
  }

  return leituras[1]; // Retorna o valor central (mediana)
}

int medirDistanciaUnica() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);

  // Dispara pulso ultrassônico de 10 microssegundos
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  // Timeout de 25.000 us (~4,3 metros)
  long duracao = pulseIn(echoPin, HIGH, 25000);

  if (duracao == 0) return 0; // Nenhum obstáculo detectado

  // Calcula distância em milímetros aplicando calibração e offset do suporte
  float mm = ((duracao * VELOCIDADE_SOM_MM_US) / 2.0) * FATOR_CALIBRACAO;
  
  return (int)(mm + 0.5) + OFFSET_SENSOR_MM; // Arredonda para o inteiro mais próximo
}
