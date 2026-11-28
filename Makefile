APP ?= hello42

.PHONY: install push repl scan

install:
	pip install mpremote

push:
	mpremote fs cp -r $(APP) :apps/
	mpremote reset

repl:
	mpremote repl

scan:
	mpremote run hexpansion-starter/i2c_scanner.py
