# Maintaining the project page

## Layout

- `docs/index.html`: authors, copy, links, figures, and citation.
- `docs/styles.css`: responsive design; the method figure becomes full-width below 1100 px.
- `docs/app.js`: task selection, playback, result tables, accessible tabs, figure enlargement, and citation copy.
- `docs/assets/` contains the public paper, figures, posters, and 14 demonstration videos.
- `scripts/prepare_assets.py` rebuilds the images and videos from the sibling `CVPR2027_XWorld` manuscript project. Use `--paper-root` for a different checkout. The script uses PyMuPDF, Pillow, FFmpeg, and ffprobe.

## Publish

Push changes to `main`. GitHub Pages is configured to serve `/docs`; `.nojekyll` keeps the page buildless. All local asset references are relative and support the `/X-World/` project subpath.

Link to the arXiv abstract page from the project page and README. Keep their BibTeX entries synchronized.

## Verification and provenance

Check JavaScript syntax with `node --check docs/app.js`. Preview at desktop, mobile, and split-pane widths. Confirm video selection and pause, the three result tabs, figure enlargement, and BibTeX copy.

Keep the benchmark table values and row order synchronized with the manuscript. The 81.7% hardware result covers the six side-mounted UR5e tasks. The shared-frame UR5e and Unitree G1 videos are qualitative examples.

Web videos are H.264 previews capped at 1280 pixels wide without upscaling. They preserve the source frame timing and use MP4 fast start so playback can begin before the full file downloads. Source recordings stay in the manuscript supplement. Web figures are derivatives of the manuscript assets.
