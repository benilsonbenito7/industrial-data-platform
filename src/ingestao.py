
import json
import os
from pathlib import Path
import boto3
from dotenv import load_dotenv


# Configuração
load_dotenv(".env.silo")

BUCKET_NAME = "industrial-data"
DATA_DIR = Path("data/raw")
CONTROL_FILE = Path("data/controlo_ingestao.json")

client = boto3.client(
    "s3",
    endpoint_url="http://127.0.0.1:9000",
    aws_access_key_id=os.getenv("SILO_ROOT_USER"),
    aws_secret_access_key=os.getenv("SILO_ROOT_PASSWORD"),
    region_name="us-east-1",
)


def carregar_controle():
    if not CONTROL_FILE.exists():
        return {}

    with CONTROL_FILE.open("r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def guardar_controle(controle):
    CONTROL_FILE.parent.mkdir(parents=True, exist_ok=True)

    with CONTROL_FILE.open("w", encoding="utf-8") as arquivo:
        json.dump(controle, arquivo, indent=4, ensure_ascii=False)


def ingerir_arquivo(file_path, controle):
    estatisticas = file_path.stat()
    nome_arquivo = str(file_path)
    object_key = f"raw/{file_path.name}"

    registo = controle.get(nome_arquivo)

    # Ignorar ficheiros que não foram alterados
    if registo and (
        registo["tamanho"] == estatisticas.st_size
        and registo["modificado"] == estatisticas.st_mtime
    ):
        print(f"Ignorado (já ingerido): {file_path.name}")
        return

    print(f"A enviar: {file_path.name}")

    client.upload_file(
        str(file_path),
        BUCKET_NAME,
        object_key,
    )

    # Só registar depois de o upload ter sucesso
    controle[nome_arquivo] = {
        "bucket": BUCKET_NAME,
        "objeto": object_key,
        "tamanho": estatisticas.st_size,
        "modificado": estatisticas.st_mtime,
    }

    guardar_controle(controle)
    print(f"Ingestão concluída: s3://{BUCKET_NAME}/{object_key}")


def main():
    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Pasta não encontrada: {DATA_DIR}")

    controle = carregar_controle()
    arquivos = sorted(DATA_DIR.glob("*.csv"))

    if not arquivos:
        print("Nenhum ficheiro CSV encontrado.")
        return

    for arquivo in arquivos:
        ingerir_arquivo(arquivo, controle)

    print("Pipeline de ingestão finalizada.")


if __name__ == "__main__":
    main()
