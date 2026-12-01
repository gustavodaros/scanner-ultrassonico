/*
 * Projeto: Sonar / Radar de Proximidade com Arduino Uno
 * Componentes: Arduino Uno, Sensor Ultrassônico HC-SR04 e Micro Servo SG90
 * Pinagem:
 *   - Servo Motor (Sinal): Pino Digital 13
 *   - Sensor HC-SR04 (Trig): Pino Digital 7
 *   - Sensor HC-SR04 (Echo): Pino Digital 6
 */

#include <Servo.h>

// Definição dos pinos digitais utilizados
const int trigPin = 7;
const int echoPin = 6;
const int servoPin = 13;

Servo meuServo;

void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  Serial.begin(9600);
  meuServo.attach(servoPin);
}

void loop() {
  // Varredura de ida: 15° a 165°
  for (int angulo = 15; angulo <= 165; angulo += 2) {
    meuServo.write(angulo);
    delay(40);
    int distancia = medirDistancia();

    Serial.print(angulo);
    Serial.print(",");
    Serial.println(distancia);
  }

  // Varredura de volta: 165° a 15°
  for (int angulo = 165; angulo >= 15; angulo -= 2) {
    meuServo.write(angulo);
    delay(40);
    int distancia = medirDistancia();

    Serial.print(angulo);
    Serial.print(",");
    Serial.println(distancia);
  }
}

int medirDistancia() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);

  // Dispara pulso ultrassônico de 10 microssegundos
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  // Lê o tempo de retorno do eco (timeout de 25 ms ~ 4 metros)
  long duracao = pulseIn(echoPin, HIGH, 25000);

  if (duracao == 0) return 0; // Nenhum obstáculo detectado

  // Converte o tempo em centímetros (velocidade do som ~ 0,034 cm/us)
  int cm = duracao * 0.034 / 2;
  return cm;
}
