# Sewing

Sewing guides and patterns in English, Italian and German.

**Open the homepage:** [English](https://laura-guerinoni.github.io/Sewing/) · [Italiano](https://laura-guerinoni.github.io/Sewing/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/de/)

## Elna Supermatic guide

An illustrated guide to the vintage Elna Supermatic sewing machine: first set-up, everyday sewing, accessories, leather, maintenance and the rubber drive pulley.

- **Slides:** [English](https://laura-guerinoni.github.io/Sewing/elna/) · [Italiano](https://laura-guerinoni.github.io/Sewing/elna/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/elna/de/). There are 74 pages, with a numbered picture for each step. The Listen button reads each page aloud with the voice on your own phone or computer.
- **A4 PDFs to print:** [English](elna/elna-supermatic-guide-en.pdf) · [Italiano](elna/elna-supermatic-guida-it.pdf) · [Deutsch](elna/elna-supermatic-anleitung-de.pdf)

This is an unofficial guide. It is not made or checked by Elna, and the steps haven't been tried on a real machine yet.
Each page says where its advice comes from, and the last two pages list the sources.

## Elna Supermatic in 3D

A 3D model of the machine to turn round and try out. Tap a lever, dial or cover, and the page says what you are doing and what changes. Five jobs go step by step: a straight seam, locking a seam, zigzag, winding a bobbin and leather.

- **Open it:** [English](https://laura-guerinoni.github.io/Sewing/3d/) · [Italiano](https://laura-guerinoni.github.io/Sewing/3d/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/3d/de/)

The model was drawn from Elna's 1957 book and from photos, so small details can differ from a real machine.

## Summer dress pattern

A short summer dress with thin straps, a fitted top and a swinging skirt, in EU sizes 34 to 46.

- **Slides:** [English](https://laura-guerinoni.github.io/Sewing/dress/) · [Italiano](https://laura-guerinoni.github.io/Sewing/dress/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/dress/de/). There are 39 pages, with a numbered picture for each step.
- **Paper pattern, full size on A4 sheets:** in [dress/pattern](dress/pattern), one PDF for each size and language. Print the first page and check the 5 cm square before you print the rest.
- **The steps as an A4 PDF:** [English](dress/summer-dress-steps-en.pdf) · [Italiano](dress/vestito-estivo-passi-it.pdf) · [Deutsch](dress/sommerkleid-schritte-de.pdf)

The pattern was drawn for this page and calculated by a program. Nobody has sewn it yet, so make a test dress from cheap fabric first.

## My body in 3D

A dressmaker's form that takes your shape. Each number stays fixed until you press Change and Save. Tap a tape line to see how to take that measurement. Numbers you haven't typed yet are estimated and marked as such.

- **Open it:** [English](https://laura-guerinoni.github.io/Sewing/body/) · [Italiano](https://laura-guerinoni.github.io/Sewing/body/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/body/de/)

The page opens in a standard EU 38. What you type stays in your own browser: nothing is sent anywhere. The tape lengths are exact, but posture and arms are not included.

## Bodice pattern

A fitted top drafted from the same measurements. Download it full size on A4 paper, or draw it yourself with a numbered picture for each step. A second part shows how to cut and sew a test top.

- **Open it:** [English](https://laura-guerinoni.github.io/Sewing/bodice/) · [Italiano](https://laura-guerinoni.github.io/Sewing/bodice/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/bodice/de/)

The drafting method comes from [How to draft a bodice block](https://inthefolds.com/blog/2016/2/22/how-to-draft-a-bodice-block) by Emily Hundt of In the Folds. The words, pictures and program are our own, and In the Folds has not checked them. Nobody has sewn this pattern yet, so sew the test first.

## Change something

- **Homepage:** `source/home.py` and `source/home.css`.
- **Text of the guide:** `source/content.py` (English), `source/it.py` and `source/de.py`.
- **Drawings:** `source/boards.py` has the numbered pictures, one for each step. `source/pics.py` has the others, with their labels in `source/labels.py`.
- **3D machine:** `3d/app/shape.js` has the shape, `machine.js` the moving parts, `main.js` what they do and `text.js` the words in all three languages. The browser runs these files as they are. `source/threed.py` writes the page around them and the homepage card.
- **3D body:** in `body/app`, `measure.js` has the measurements and their estimates, `shape.js` turns them into a body, `view.js` draws it and `words.js` has the text in all three languages.
- **Bodice pattern:** in `bodice/app`, `draft.js` calculates the points, `steps.js` draws the pictures, `pdf.js` writes the A4 pages and `text.js` has the text. `source/measured.py` writes the pages around both programs and their homepage cards.
- **Dress:** `source/dress/draft.py` calculates the pieces, `pattern.py` writes the paper pattern, `dress_text.py` has the text in all three languages and `dress_pics.py` the pictures.

To build the pages again, run this for `en`, `it` and `de` from the `source` folder:

```bash
GUIDE_LANG=en python3 site.py ../elna && GUIDE=dress GUIDE_LANG=en python3 site.py ../dress && GUIDE_LANG=en python3 home.py ..
```

For a paper pattern in your own measurements (bust, waist and hip in cm), run this in `source/dress` and save the page as a PDF:

```bash
GUIDE_LANG=en python3 pattern.py 90,74,99 print.html
```

To make a PDF, run `GUIDE_LANG=en python3 printed.py print.html`, open `print.html` in Chrome and save it as a PDF.
