.PHONY: build test demo grafico serve assets check clean
build:
	python3 -m compileall -q src bin/ara1342
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1342 demo
grafico:
	./bin/ara1342 grafico assets/grafico.svg
serve:
	./bin/ara1342 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1342 grafico /tmp/ara1342-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1342-grafico-check.svg
	./bin/ara1342 demo > /dev/null
	./bin/ara1342 arquivo exemplo/filmes.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
