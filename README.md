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

## Colette dress: a study

An unofficial study of the Colette dress by Dressmaking Amóre: a top with a cup and thin straps, and a skirt with 10 godets. The pattern is sold only inside [the maker's course](https://dressmakingwithtiana.vipmembervault.com/products/courses/view/1187033). This study does not replace it.

- **Slides:** [English](https://laura-guerinoni.github.io/Sewing/dress/) · [Italiano](https://laura-guerinoni.github.io/Sewing/dress/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/dress/de/). There are 37 pages: photos and videos of the real dress, every pattern piece with its sizes, and a numbered picture for each sewing step. The Listen button reads each page aloud.
- **A4 PDFs to print:** [English](dress/colette-dress-study-en.pdf) · [Italiano](dress/vestito-colette-studio-it.pdf) · [Deutsch](dress/kleid-colette-studie-de.pdf)

The sizes were measured from the maker's short videos, for the sample dress in size US 4 (EU 36). Each fact has a tag: **Sure** (seen clearly), **Fairly sure** (measured and checked against the piece it is sewn to) or **Best guess** (not shown, worked out from how similar dresses are sewn). The drawings were made for this study. The photos and videos are shown from the original posts on YouTube, Instagram and Pinterest, not copied. Nobody has sewn the dress from this study yet, so make the test top first.

## My body in 3D

A dressmaker's form that takes your shape. Each number stays fixed until you press Change and Save. Tap a tape line to see how to take that measurement. Numbers you haven't typed yet are estimated and marked as such.

- **Open it:** [English](https://laura-guerinoni.github.io/Sewing/body/) · [Italiano](https://laura-guerinoni.github.io/Sewing/body/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/body/de/)

The page opens with my own measurements, kept in `mine.js` at the top of the site; the bodice pattern uses them too. Without that file it opens in a standard EU 38. What you type stays in your own browser: nothing is sent anywhere. Legs and arms appear once you add one of their numbers. The tape lengths are exact, but the posture is simplified. Save as a file keeps your numbers; Open a file adds the numbers in a file to the ones already there.

Under the measurements, Your silhouette names your body shape from bust, waist and hips, with the FFIT method from clothing research. A file can also carry a `shape` part, proportions measured from a video (how deep the body is against how wide at waist, high hip and hips, the depth at the crotch, the length and widths of the foot, the outline of the back seen from the side, from the shoulder blades to the thigh, and how steeply the shoulders fall from the neck), and a `types` part with notes from other analyses. Both stay in the file and in your browser, like the numbers.

A `talks` part adds links to two presentations under Your silhouette: Hourglass: what suits you (`body/look/`), the clothes that suit my shape, with freely licensed photos, and What the four books say (`body/books/`), the names four style books and FFIT give my shape. Both summarise the books in our own words, with page numbers; the books' own photos are not copied.

## Bodice pattern

A fitted top drafted from the same measurements. Download it full size on A4 paper, or draw it yourself with a numbered picture for each step. A second part shows how to cut and sew a test top.

- **Open it:** [English](https://laura-guerinoni.github.io/Sewing/bodice/) · [Italiano](https://laura-guerinoni.github.io/Sewing/bodice/it/) · [Deutsch](https://laura-guerinoni.github.io/Sewing/bodice/de/)

The drafting method comes from [How to draft a bodice block](https://inthefolds.com/blog/2016/2/22/how-to-draft-a-bodice-block) by Emily Hundt of In the Folds. The words, pictures and program are our own, and In the Folds has not checked them. Nobody has sewn this pattern yet, so sew the test first.

## Change something

- **Homepage:** `source/home.py` and `source/home.css`.
- **Text of the guide:** `source/content.py` (English), `source/it.py` and `source/de.py`.
- **Drawings:** `source/boards.py` has the numbered pictures, one for each step. `source/pics.py` has the others, with their labels in `source/labels.py`.
- **3D machine:** `3d/app/shape.js` has the shape, `machine.js` the moving parts, `main.js` what they do and `text.js` the words in all three languages. The browser runs these files as they are. `source/threed.py` writes the page around them and the homepage card.
- **3D body:** in `body/app`, `measure.js` has the measurements and their estimates, `shape.js` turns them into a body, `limbs.js` adds the legs and arms, `view.js` draws it and `words.js` has the text in all three languages.
- **Bodice pattern:** in `bodice/app`, `draft.js` calculates the points, `steps.js` draws the pictures, `pdf.js` writes the A4 pages and `text.js` has the text. `source/measured.py` writes the pages around both programs and their homepage cards.
- **Presentations from the 3D body:** `source/talks_text.py` has the text in all three languages, `source/talks_photos.json` says who took each photo in `body/look/img/` and under which licence, and `source/talks.py` builds both with the slide controls of the guides.
- **Dress study:** `source/dress/dress_text.py` has the text in all three languages, with `[1]`, `[2]` and `[3]` for the Sure, Fairly sure and Best guess tags. `source/dress/dress_pics.py` has the pictures. `source/dress_card.py` is its homepage card.

To build the pages again, run this for `en`, `it` and `de` from the `source` folder:

```bash
GUIDE_LANG=en python3 site.py ../elna && GUIDE=dress GUIDE_LANG=en python3 site.py ../dress && GUIDE_LANG=en python3 home.py .. && GUIDE_LANG=en python3 talks.py ..
```

To make a PDF, run `GUIDE_LANG=en python3 printed.py print.html` (add `GUIDE=dress` for the dress study), open `print.html` in Chrome and save it as a PDF, A4 lying sideways, with background graphics on.
