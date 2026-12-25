# Sewing

Sewing guides and patterns in English, Italian and German.

**Open the homepage:** [English](https://laura-guerinoni.github.io/Sewing/) · [Italiano](https://laura-guerinoni.github.io/Sewing/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/de/)

## Elna Supermatic guide

An illustrated guide to the vintage Elna Supermatic sewing machine: first set-up, everyday sewing, accessories, leather, maintenance and the rubber drive pulley.

- **Slides:** [English](https://laura-guerinoni.github.io/Sewing/elna/) · [Italiano](https://laura-guerinoni.github.io/Sewing/elna/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/elna/de/). There are 74 pages, with a numbered picture for each step. The Listen button reads each page aloud with the voice on your own phone or computer.
- **A4 PDFs to print:** [English](elna/elna-supermatic-guide-en.pdf) · [Italiano](elna/elna-supermatic-guida-it.pdf) · [Deutsch](elna/elna-supermatic-anleitung-de.pdf)

This is an unofficial guide. It is not made or checked by Elna, and the steps haven't been tried on a real machine yet.
Each page says where its advice comes from, and the last two pages list the sources.

## Change something

- **Homepage:** `source/home.py` and `source/home.css`.
- **Text of the guide:** `source/content.py` (English), `source/it.py` and `source/de.py`.
- **Drawings:** `source/boards.py` has the numbered pictures, one for each step. `source/pics.py` has the others, with their labels in `source/labels.py`.

To build the pages again, run this for `en`, `it` and `de` from the `source` folder:

```bash
GUIDE_LANG=en python3 site.py ../elna && GUIDE_LANG=en python3 home.py ..
```

To make a PDF, run `GUIDE_LANG=en python3 printed.py print.html`, open `print.html` in Chrome and save it as a PDF.
