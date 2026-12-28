# Rifai i conti. Serve Node 20 e Python 3.11+ con requirements.txt (vedi README).
# Usa .venv/bin/python se c'e', altrimenti python3.
PY ?= $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || echo python3)
NODE ?= node
export PYTHONDONTWRITEBYTECODE = 1

.PHONY: test studio tutto

# veloce, pochi secondi: cifre del sito, dati ISTAT, file copiati, prove dello studio
test:
	$(NODE) tests/published_figures.js
	$(NODE) tests/sensitivity.js
	$(NODE) tests/jobs_k.js
	$(PY) -m unittest -v tests/test_source.py tests/test_dati_istat.py tests/test_modello_studio.py tests/test_studio.py
	cd studio/kalman && $(abspath $(PY)) test_balance.py && $(abspath $(PY)) test_agents.py

# lento, qualche minuto: riesegue lo studio e ricontrolla le tabelle
studio:
	$(PY) tools/rifai_studio.py
	$(PY) -m unittest -v tests/test_studio.py

tutto: test studio
