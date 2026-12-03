# Deploy no VPS

Passo a passo para colocar o bot rodando sozinho, 2x por dia, num servidor Linux (Ubuntu/Debian como exemplo).

## 1. Preparar o servidor

```bash
sudo useradd -r -m -d /opt/palmeiras-em-numeros palmeiras
sudo -u palmeiras git clone https://github.com/richasrichasrichas/PALMEIRAS-EM-NUMEROS-2.0.git /opt/palmeiras-em-numeros
cd /opt/palmeiras-em-numeros
sudo -u palmeiras python3 -m venv .venv
sudo -u palmeiras .venv/bin/pip install -r requirements.txt
```

## 2. Configurar segredos

```bash
sudo -u palmeiras cp .env.example .env
sudo -u palmeiras nano .env   # preencher API_FOOTBALL_KEY e as 4 chaves do X
```

## 3. Testar sem postar de verdade

```bash
cd /opt/palmeiras-em-numeros/CODE
sudo -u palmeiras /opt/palmeiras-em-numeros/.venv/bin/python main.py --dry-run
```

Confirme que o texto gerado faz sentido antes de habilitar o agendamento.

## 4. Testar postando de verdade (uma vez)

```bash
sudo -u palmeiras /opt/palmeiras-em-numeros/.venv/bin/python main.py
```

Confira no X que o tweet saiu na conta do bot.

## 5. Agendar com systemd timer (recomendado)

```bash
sudo cp deploy/palmeiras-bot.service /etc/systemd/system/
sudo cp deploy/palmeiras-bot.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now palmeiras-bot.timer
sudo systemctl list-timers | grep palmeiras
```

Ajuste os horários em `palmeiras-bot.timer` se quiser postar em outros momentos
do dia (ex.: 1x de manhã sem jogo, e perto do horário do jogo quando houver).

### Alternativa: cron puro

```bash
sudo -u palmeiras crontab -e
# adicionar:
0 9,20 * * * /opt/palmeiras-em-numeros/.venv/bin/python /opt/palmeiras-em-numeros/CODE/main.py >> /opt/palmeiras-em-numeros/data/cron.log 2>&1
```

## 6. Acompanhar logs

```bash
sudo journalctl -u palmeiras-bot.service -f      # via systemd
tail -f /opt/palmeiras-em-numeros/data/bot.log    # log da aplicação
```

## Observações

- O plano free da API-Football permite 100 requisições/dia; cada execução do
  bot usa entre 1 e 5 requisições — rodando 2x/dia sobra folga enorme.
- O app do X precisa ter permissão **Read and Write** (em developer.x.com, na
  aba "User authentication settings" do seu App). Se as chaves foram geradas
  antes de ativar essa permissão, regenere o Access Token/Secret.
- `data/state.json` guarda o histórico de posts para não repetir — é gerado
  em runtime e fica fora do git (está no `.gitignore` de propósito). Não
  apague o arquivo sem necessidade; cada servidor mantém o seu próprio.
