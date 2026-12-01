import json
from pathlib import Path
from tempfile import NamedTemporaryFile


def formatar_timestamp(segundos: float) -> str:
    segundos_inteiros, milissegundos = divmod(round(segundos * 1000), 1000)
    minutos, segundos_inteiros = divmod(segundos_inteiros, 60)
    horas, minutos = divmod(minutos, 60)
    return f"{horas:02d}:{minutos:02d}:{segundos_inteiros:02d}.{milissegundos:03d}"


def transcrever(origem: Path, destino: Path, modelo: str, idioma: str | None) -> bool:
    if origem.resolve() == destino.resolve():
        raise ValueError("Escolha um arquivo de saída diferente da mídia original.")
    extensao = destino.suffix.lower()
    if extensao not in {".txt", ".json"}:
        raise ValueError("Escolha um arquivo de saída .txt ou .json.")

    import av
    from faster_whisper import WhisperModel

    try:
        with av.open(str(origem)) as midia:
            if not midia.streams.audio:
                raise ValueError("O arquivo não contém uma faixa de áudio.")
    except av.FFmpegError as erro:
        raise ValueError("Não foi possível abrir a mídia. Verifique o arquivo selecionado.") from erro

    motor = WhisperModel(modelo, device="cpu", compute_type="int8")
    segmentos, _ = motor.transcribe(str(origem), language=idioma, vad_filter=True)

    trechos = []
    for segmento in segmentos:
        texto = segmento.text.strip()
        if texto:
            trechos.append({
                "inicio": formatar_timestamp(segmento.start),
                "fim": formatar_timestamp(segmento.end),
                "texto": texto,
            })

    temporario = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destino.parent, delete=False
        ) as saida:
            temporario = Path(saida.name)
            if extensao == ".json":
                json.dump(trechos, saida, ensure_ascii=False, indent=2)
                saida.write("\n")
            else:
                for trecho in trechos:
                    saida.write(f"[{trecho['inicio']} --> {trecho['fim']}] {trecho['texto']}\n")
        temporario.replace(destino)
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)

    return bool(trechos)
