PYTHON ?= python3
.PHONY: all install test results
all: test results

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -B -m unittest -v test_analysis

results:
	$(PYTHON) -B analysis.py
