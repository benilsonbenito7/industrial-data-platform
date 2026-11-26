
import csv
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUTPUT_FILE = Path("data/raw/sensor_readings.csv")

MACHINES = [
    "MOTOR-001",
    "MOTOR-002",
    "MOTOR-003",
    "PUMP-001",
    "COMPRESSOR-001",
]

FIELDS = [
    "event_id",
    "machine_id",
    "event_timestamp",
    "temperature_c",
    "vibration_mm_s",
    "pressure_bar",
    "energy_kwh",
    "operating_status",
]

random.seed()

def generate_reading(machine_id, index, timestamp):
    # Valores normais
    temperature = round(random.uniform(55, 80), 2)
    vibration = round(random.uniform(1, 4), 2)
    pressure = round(random.uniform(3, 8), 2)
    energy = round(random.uniform(5, 25), 2)
    status = "RUNNING"

    # Cenário 1: motor a aquecer progressivamente
    if machine_id == "MOTOR-002":
        temperature = round(60 + index * 3.5, 2)
        vibration = round(1.5 + index * 0.45, 2)

    # Cenário 2: anomalias de temperatura e vibração
    if machine_id == "MOTOR-003" and index >= 5:
        temperature = round(random.uniform(95, 115), 2)
        vibration = round(random.uniform(7, 12), 2)

    # Cenário 3: máquinas paradas ou em manutenção
    if index % 13 == 0:
        status = "STOPPED"

    if index % 17 == 0:
        status = "MAINTENANCE"

    return {
        "event_id": str(uuid.uuid4()),
        "machine_id": machine_id,
        "event_timestamp": timestamp.isoformat(),
        "temperature_c": temperature,
        "vibration_mm_s": vibration,
        "pressure_bar": pressure,
        "energy_kwh": energy,
        "operating_status": status,
    }


def main():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)
    readings = []

    # Gerar 47 registos base, distribuídos pelas máquinas
    machine_counts = {machine: 0 for machine in MACHINES}

    for i in range(47):
        machine = MACHINES[i % len(MACHINES)]
        machine_index = machine_counts[machine]
        machine_counts[machine] += 1

        timestamp = now - timedelta(minutes=47 - i)

        reading = generate_reading(
            machine,
            machine_index,
            timestamp,
        )

        readings.append(reading)

    # Cenário 4: valores em falta
    readings[8]["temperature_c"] = ""
    readings[21]["pressure_bar"] = ""

    # Cenário 5: valores inválidos em colunas numéricas
    readings[12]["temperature_c"] = "N/A"
    readings[35]["vibration_mm_s"] = "INVALID"

    # Cenário 6: duplicados exatos de três registos anteriores
    for index in [4, 17, 32]:
        readings.append(readings[index].copy())

    # Total: 50 registos, incluindo 3 duplicados
    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(readings)

    print("Simulação concluída!")
    print(f"Total de registos: {len(readings)}")
    print("Registos base: 47")
    print("Duplicados adicionados: 3")
    print("Valores em falta: 2")
    print("Valores inválidos: 2")
    print(f"Ficheiro: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
