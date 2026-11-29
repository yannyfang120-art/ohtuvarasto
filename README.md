# ohtuvarasto

[![CI](https://github.com/yannyfang120-art/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/yannyfang120-art/ohtuvarasto/actions)

[![codecov](https://codecov.io/github/yannyfang120-art/ohtuvarasto/graph/badge.svg?token=8RKUYT7SH2)](https://codecov.io/github/yannyfang120-art/ohtuvarasto)

## Asennus ja käynnistys

Asenna riippuvuudet [uv](https://docs.astral.sh/uv/)-työkalulla:

```sh
uv sync
```

Käynnistä web-käyttöliittymä komennolla:

```sh
uv run python src/app.py
```

Avaa sovellus selaimessa osoitteessa http://127.0.0.1:5000. Varastot säilyvät
muistissa sovelluksen suorituksen ajan.

Testit suoritetaan komennolla:

```sh
uv run pytest
```
