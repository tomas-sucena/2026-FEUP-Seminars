DOCS_DIR = docs/
CODE_DIR = src/
IMAGES_DIR = $(DOCS_DIR)/figures
ACM_DIR = $(DOCS_DIR)/ACM
LATEX_DIR = $(DOCS_DIR)/build

.phony: report
report:
	@ mkdir -p $(LATEX_DIR)
	@ cp $(DOCS_DIR)/report.tex $(LATEX_DIR)
	@ cp $(DOCS_DIR)/references.bib $(LATEX_DIR)
#	@ cp -r $(CODE_DIR) $(LATEX_DIR)
	@ cp -r $(IMAGES_DIR) $(LATEX_DIR)
	@ cp -r $(ACM_DIR)/. $(LATEX_DIR)
	pdflatex --output-directory=$(LATEX_DIR)/ $(LATEX_DIR)/report.tex
	cd $(LATEX_DIR) && bibtex report
	pdflatex --output-directory=$(LATEX_DIR)/ $(LATEX_DIR)/report.tex
	pdflatex --output-directory=$(LATEX_DIR)/ $(LATEX_DIR)/report.tex
	@ mv $(LATEX_DIR)/report.pdf $(DOCS_DIR)/report.pdf

.phony: clean
clean:
	@ rm -rf $(LATEX_DIR)