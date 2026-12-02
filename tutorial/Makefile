# pdflatex main.tex twice (references, page counters); needs the packages listed in README.md
all: main.pdf
main.pdf: main.tex preamble.tex chapters/*.tex figures/* legacy/legacy_pages.pdf
	pdflatex -interaction=nonstopmode main.tex
	pdflatex -interaction=nonstopmode main.tex
fig1b:
	cd figures && pdflatex -interaction=nonstopmode fig1b.tex
clean:
	rm -f main.aux main.log main.out main.pdf figures/fig1b.aux figures/fig1b.log
