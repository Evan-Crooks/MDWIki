# Makefile for Flask App

.PHONY: run venv install clean

venv:
	python -m venv .venv

install: venv
	.venv\Scripts\pip install -r requirements.txt

run:
	.venv\Scripts\python app.py

wikify:
	.venv\Scripts\python wikify.py

pull:
	.venv\Scripts\python pullFromCouch.py

both: wikify run

full: install wikify run

clean:
	rmdir /S /Q .venv
	del /Q __pycache__\*
