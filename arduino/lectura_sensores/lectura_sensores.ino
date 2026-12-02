// Conexiones en Proteus (simulación de Arduino UNO R3):
// - Potenciómetro POT-HG -> cursor conectado a A0; extremos a +5V y GND.
// - Sensor LM35          -> pin de salida (Vout) a A1; alimentación a +5V y GND.
// - Enlace UART (9600 8N1) -> TX del Arduino (pin 1) conectado a RXD del COMPIM.

const unsigned long BAUDIOS = 9600;
const unsigned long PERIODO_MS = 100; // Muestreo cada 100 ms (10 Hz)
unsigned long ultimo_ms = 0;

void setup() {
  Serial.begin(BAUDIOS);
  Serial.println("# t_ms,A0,A1");
}

void loop() {
  unsigned long ahora_ms = millis();
  if (ahora_ms - ultimo_ms >= PERIODO_MS) {
    ultimo_ms = ahora_ms;

    int raw_a0 = analogRead(A0);
    int raw_a1 = analogRead(A1);

    Serial.print(ahora_ms);
    Serial.print(",");
    Serial.print(raw_a0);
    Serial.print(",");
    Serial.println(raw_a1);
  }
}
