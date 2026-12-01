# Transcritor

Aplicativo para Windows que salva a fala de um vídeo ou áudio em TXT ou JSON, em UTF-8, com o início e o fim de cada trecho. A transcrição utiliza o [faster-whisper](https://github.com/SYSTRAN/faster-whisper) e roda no computador, com CPU e quantização INT8. O PyAV lê a faixa de áudio com as bibliotecas do FFmpeg incluídas no pacote.

## Como usar

1. Abra `Transcritor.exe` no Windows de 64 bits. Mantenha a pasta `_internal` ao lado do executável.
2. Clique em **Selecionar…** e escolha o vídeo ou áudio, como MP4, MKV, MOV, MP3 ou WAV.
3. Escolha o idioma falado ou deixe **Detectar automaticamente**. O texto é gerado no idioma original.
4. Escolha **TXT** ou **JSON** em **Formato de saída**.
5. Clique em **Transcrever…**, escolha onde salvar o arquivo e aguarde a confirmação na janela.

O primeiro uso de cada modelo precisa de internet para baixar os pesos do Hugging Face. Depois de baixar o modelo, você pode reutilizá-lo sem internet. O aplicativo processa a mídia localmente.

O modelo `base` é o padrão. `tiny` é a opção mais rápida e leve. `small` costuma reconhecer melhor a fala, mas exige mais tempo e memória. Se a mídia não tiver uma faixa de áudio, o aplicativo mostra um erro. Se nenhuma fala for detectada, o TXT fica vazio, o JSON contém `[]` e a janela informa o resultado.

## Formatos de saída

Cada trecho traz o horário de início e fim a partir do começo da mídia, no formato `HH:MM:SS.mmm`. O TXT usa uma linha por trecho.

```text
[00:00:01.240 --> 00:00:04.870] Bem-vindos à apresentação.
```

O JSON contém uma lista de trechos com os campos `inicio`, `fim` e `texto`.

```json
[
  {
    "inicio": "00:00:01.240",
    "fim": "00:00:04.870",
    "texto": "Bem-vindos à apresentação."
  }
]
```

## Como trabalhar em outro computador

No Windows x64, instale Git e Python 3.13 de 64 bits com `pip` e Tkinter. No PowerShell, execute os comandos abaixo para clonar o projeto, instalar as dependências e abrir a interface pelo código-fonte.

```powershell
git clone https://github.com/ppgalindof/transcritor.git
cd transcritor
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe .\transcritor.py
```

`transcritor.py` contém a interface. `transcricao.py` lê a mídia e gera os arquivos TXT e JSON. `requirements.txt` define as dependências de execução e `requirements-build.txt` acrescenta o PyInstaller. Ambos usam as versões de dependências transitivas registradas em `constraints-windows.txt`.

O ambiente virtual, os modelos, o executável e a pasta `_internal` são gerados ou baixados no computador onde serão usados. O clone traz o código, as dependências declaradas e o script de compilação.

## Como gerar o executável

Após instalar as dependências de compilação, execute na raiz do clone.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
```

A compilação gera `dist\Transcritor\Transcritor.exe` e a pasta `dist\Transcritor\_internal`. A pasta `_internal` contém o Python e as bibliotecas de execução. Para mover o aplicativo para a raiz do repositório ou outro local, leve o `.exe` e a pasta `_internal` juntos. Os modelos são baixados separadamente ao serem selecionados para transcrição.
