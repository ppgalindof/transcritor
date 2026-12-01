from pathlib import Path
from tempfile import NamedTemporaryFile


def transcrever(origem: Path, destino: Path, modelo: str, idioma: str | None) -> bool:
    if origem.resolve() == destino.resolve():
        raise ValueError("Escolha um arquivo de saída diferente da mídia original.")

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

    temporario = None
    encontrou_fala = False
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destino.parent, delete=False
        ) as saida:
            temporario = Path(saida.name)
            for segmento in segmentos:
                texto = segmento.text.strip()
                if texto:
                    saida.write(f"{texto}\n")
                    encontrou_fala = True
        temporario.replace(destino)
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)

    return encontrou_fala
