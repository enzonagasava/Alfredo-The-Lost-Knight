# Alfredo: The Lost Knight

Jogo de plataforma 2D em `Python` usando `pygame`, com:
- Tela de **menu** com comandos de controle
- **Pulo** e **movimento** com colisão (plataformas)
- **Tiro** com `CTRL`
- **Inimigos** patrulhando
- **Moedas** e condição de vitória (atingir a porta do castelo após pontuação)

## Requisitos
- `Python 3.10+`
- `pygame`
- `pyinstaller`

## Como rodar (no Linux / para testar)
Crie/ative um ambiente virtual (recomendado):
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

## Como compilar para Windows (gera `.exe`)
1. Instale dependências:
```bash
python -m pip install -r requirements.txt
```
2. Compile com PyInstaller (opção mais “robusta”):
```bash
pyinstaller --noconsole --onefile --collect-all pygame main.py
```

O executável sai em `dist/`.

### Sobre assets (imagens/sons)
Este projeto **não depende de arquivos externos**: as “sprites” e o estilo são desenhados via código (sem pasta `assets`).
Então, para o ZIP da entrega, basta enviar o `.exe` (e quaisquer arquivos que o PyInstaller gerar).

## Controles
- `Setas` / `A,D` - mover
- `Espaço` / `W` - pular
- `CTRL` - atirar
- `P` - pausar
- `ESC` - voltar ao menu
- `R` - reiniciar (na vitória/derrota)

