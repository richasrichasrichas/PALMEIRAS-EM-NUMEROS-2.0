# Palmeiras em Números 2.0 🟢⚪

Bot do X (Twitter) que posta estatísticas do Palmeiras automaticamente:

- **Dias sem jogo**: posta uma estatística curiosa da temporada (aproveitamento,
  gols, artilheiro, assistências, posição na tabela, forma recente...),
  evitando repetir o mesmo tipo de stat em sequência.
- **Dias de jogo**: posta um preview do confronto do dia (adversário,
  competição, horário, local e últimos confrontos diretos).

## Arquitetura

```
CODE/
  config.py          # carrega .env e resolve configurações
  api_client.py       # cliente da API-Football (dados de jogos/stats)
  stats_engine.py      # escolhe e formata o texto do tweet
  state.py            # memória em JSON p/ não repetir posts
  twitter_client.py    # publica no X via tweepy (API v2, OAuth1 user)
  main.py             # orquestra: decide dia de jogo x stat do dia, posta
deploy/
  palmeiras-bot.service / .timer   # systemd p/ rodar automaticamente
  README_DEPLOY.md                 # passo a passo de deploy no VPS
```

### Fonte de dados

Usamos a [API-Football](https://www.api-football.com/) (plano free, 100
requisições/dia, sem cartão). A ideia original do projeto era raspar o
fbref.com, mas o fbref bloqueia requisições automatizadas com Cloudflare —
inviável para rodar sem supervisão num servidor. A API-Football cobre o
Brasileirão Série A por completo (fixtures, stats de jogadores, standings).

IDs já resolvidos: `TEAM_ID=121` (Palmeiras), `LEAGUE_ID=71` (Brasileirão
Série A).

## Rodando localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edite .env com suas chaves (API-Football + X)

cd CODE
python main.py --dry-run   # só imprime o tweet, não publica
python main.py             # publica de verdade
```

## Credenciais necessárias

1. **API-Football**: crie conta gratuita em
   [dashboard.api-football.com](https://dashboard.api-football.com/register)
   e copie a API key para `API_FOOTBALL_KEY`.
2. **X (Twitter)**: crie um App em [developer.x.com](https://developer.x.com/)
   para a conta do bot, ative permissão **Read and Write**, e gere:
   API Key/Secret + Access Token/Secret (autenticação OAuth1 de usuário —
   necessária para postar tweets no tier free da API v2).

## Deploy em produção (VPS)

Veja [`deploy/README_DEPLOY.md`](deploy/README_DEPLOY.md) — inclui unit files
de systemd (timer rodando 2x/dia) e alternativa com cron puro.

## Licença

Ver [LICENSE.md](LICENSE.md).
