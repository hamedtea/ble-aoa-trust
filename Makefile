PY ?= python3
.PHONY: list preprocess run figures all test clean
list:        ; $(PY) main.py list
preprocess:  ; $(PY) main.py preprocess
run:         ; $(PY) main.py run
figures:     ; $(PY) main.py figures
all:         ; $(PY) main.py all
test:        ; $(PY) -m pytest -q
clean:       ; rm -rf results/cache results/figures results/tables data/interim/*.npz
