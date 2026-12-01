PY ?= $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || echo python3)
ID ?= basel-convention-1989
LABEL ?= Article 25

.PHONY: check build test verify cite site clean

# Everything that can be decided without the network: schema, hashes, unit spans,
# anchors, relations, and the regeneration of every committed generated file.
check:
	$(PY) tools/build.py --check

# Regenerate build/, INDEX.md, views/, EXAMPLES.md and site/ from committed inputs.
build:
	$(PY) tools/build.py

test: build
	$(PY) -m unittest discover -s tests -v

# The acquisition side: stored originals, extraction and segmentation.
verify:
	$(PY) tools/acquire.py --check
	$(PY) tools/extract_parties.py --check
	for id in $(shell $(PY) -c "import sys; sys.path.insert(0, 'tools'); import corpuslib as l; print(' '.join(r['id'] for r in l.load_instruments() if r['versions']))"); do \
		$(PY) tools/extract_text.py $$id --check || exit 1; \
		$(PY) tools/segment.py $$id --check || exit 1; \
	done
	$(PY) tools/build.py --report

cite:
	$(PY) tools/cite.py $(ID) --label "$(LABEL)"

site: build

clean:
	rm -rf build INDEX.md EXAMPLES.md views site
