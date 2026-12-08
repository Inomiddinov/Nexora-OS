SHELL := /bin/bash
.PHONY: setup packages validate iso test release clean vm
setup:
	bash scripts/build.sh setup
packages:
	bash scripts/build.sh packages
validate:
	python3 scripts/validate.py
test: validate
	python3 -m unittest discover -s tests -v
iso: test
	bash scripts/build.sh iso
release: iso
	bash scripts/build.sh release
vm:
	bash scripts/vm.sh
clean:
	python3 scripts/builddir.py clean
