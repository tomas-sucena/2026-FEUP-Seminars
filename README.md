# Data Interoperability Workshop

***Designing an Interoperable Dataset Based on Meteorological Data from the 2020 NRP Sagres excursion***

### Authors

| Name | Student ID |
|:----:|:----------:|
| João Dias da Silva | 202108713 |
| Tomás Sucena Lopes | 202108701 |

## Context

This project was developed for the Seminars course, which is part of the Masters in Informatics and Computing Engineering (MEIC) at the Faculty of Engineering of the University of Porto (FEUP). More specifically, it is the output of the Data Interoperability workshop taught by prof. Mariana Curado Malta.

The objective of this project was to take a dataset rated three-stars or lower in the Five-Star Open Data model and bring its classification up to the maximum score by transforming it to RDF, according to the standard data interoperability practices. To that end, we selected a dataset concerning observations measured aboard the 2020 NRP Sagres excursion (e.g., water temperature, wind speed, etc.).

For a comprehensive overview of the dataset transformation process, please read our report, which you can find [here](docs/report.pdf).

## Repository Structure

This repository is logically divided into the following directories:

- `data/` - Hosts the original [CSV dataset](data/sailmt.csv), as well as the new [RDF version](data/sailmt.ttl), which was obtained by executing the conversion pipeline.
- `docs/` - Stores the report and the files needed to compile it, namely the ACM template and the [LaTeX file](docs/report.tex).
- `src/` - Contains the source code of this project, which includes the [SHACL file](src/shacl.ttl) and the [conversion pipeline](src/pipeline.py).
