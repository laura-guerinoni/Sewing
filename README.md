# Sewing

An illustrated guide to the vintage **Elna Supermatic** sewing machine, in English, Italian and German:
first set-up, everyday sewing, accessories, leather, maintenance and the rubber drive pulley.

**Open it:** [English](https://laura-guerinoni.github.io/Sewing/) · [Italiano](https://laura-guerinoni.github.io/Sewing/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/de/)

- 68 slides with drawings. The Listen button reads each page aloud with the voice on your own phone or computer.
- A4 PDFs to print: [English](elna-supermatic-guide-en.pdf) · [Italiano](elna-supermatic-guida-it.pdf) · [Deutsch](elna-supermatic-anleitung-de.pdf)

This is an unofficial guide. It is not made or checked by Elna, and the steps haven't been tried on a real machine yet.
Each page says where its advice comes from, and the last two pages list the sources.

## Change something

The text is in `source/content.py` (English), `source/it.py` and `source/de.py`. The drawings are in `source/pics.py`, and their labels in `source/labels.py`. The numbered pictures, one for each step, are in `source/boards.py`.
To build the pages again, run this for `en`, `it` and `de` from the `source` folder:

```bash
GUIDE_LANG=en python3 site.py ..
```

To make a PDF, run `GUIDE_LANG=en python3 printed.py print.html`, open `print.html` in Chrome and save it as a PDF.
