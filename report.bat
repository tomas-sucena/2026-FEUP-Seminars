@echo off

set "DocsDir=docs"
set "ImagesDir=%DocsDir%\figures"
set "LatexDir=%DocsDir%\build"

:: create the build directory if it doesn't exist
if not exist "%LatexDir%" mkdir "%LatexDir%"

:: copy the references file into the build folder
xcopy /q "%DocsDir%\references.bib" "%LatexDir%"

:: copy the images into the build folder
xcopy /e /i /q "%ImagesDir%" "%LatexDir%\figures"

:: compile the report
latexmk -pdf -shell-escape -outdir=%LatexDir% %DocsDir%\report.tex

:: move the PDF back to the 'docs' folder
move /y "%LatexDir%\report.pdf" "%DocsDir%\report.pdf"

:: delete the output folder
rd /s /q "%LatexDir%"
