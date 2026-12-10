# Tumour cell fraction on H&E, with referral of uncertain cases

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/filo888/tumour-cell-fraction-ai/blob/main/notebook/tumour_cell_fraction.ipynb)
&nbsp;**[Live demo](https://filo888.github.io/tumour-cell-fraction-ai/)**

Before NGS, a pathologist estimates the tumour cell fraction of the specimen. Most assays need 20–30% tumour cells, and the visual
estimate varies widely between observers. This project estimates the fraction directly from H&E with a frozen pathology foundation model and a
linear model, without segmenting nuclei, and gives every estimate a 90% interval. When the interval crosses the adequacy cut-off,
the specimen goes back to the pathologist instead of being decided automatically.

Oral presentation at the SIAPEC-IAP 2026 annual congress (Torino, 16–18 December 2026).

## Results on 2,240 held-out test specimens (40 fields each, 19 organs)

| Measure | Value |
| --- | --- |
| Mean absolute error of the tumour cell fraction | 6.3 percentage points (95% CI 5.5–7.2) |
| Correlation with the reference | r = 0.94 |
| Specimens within 10 points | 82% |
| Error when only the organ is known (no image) | 19.3 points |
| 90% interval: half-width / references inside it | ±11.7 points / 88% |
| Inadequate specimens (< 20%) called adequate, estimate alone | 202 of 511 (40%) |
| Inadequate specimens called adequate, with referral | 20 of 511 (4%) |
| Specimens decided automatically / referred | 70% / 30% |
| Error for organs held out of training | 13.2 points |

Per 100 specimens at the 20% cut-off, false-adequate calls fall from 9 to 1, and 30 specimens are referred for a manual count.

## Method in brief

1. **Data**: [PanNuke](https://warwick.ac.uk/fac/cross_fac/tia/data/pannuke): 7,901 H&E fields (256 × 256 px, 0.25 µm/px) from 19 organs, with
   189,744 nuclei typed as neoplastic, inflammatory, connective, epithelial or dead. Reference fraction = neoplastic ÷ all viable nuclei.
2. **Features**: Phikon-v2 (ViT-L/16, Owkin), frozen; embedding = CLS token + mean patch token.
3. **Model**: ridge regression of tumour and total nuclei per field; penalty chosen by cross-validation inside the training fold.
4. **Specimens**: 40 fields of one organ (about 1,000 nuclei); fraction = Σ predicted tumour nuclei ÷ Σ predicted nuclei.
5. **Uncertainty**: split conformal prediction; the interval half-width is set on a calibration fold.
6. **Validation**: the three official PanNuke folds rotated (train / calibrate / test), so every fold is tested once.
7. **Decision**: whole interval ≥ cut-off → adequate; whole interval < cut-off → inadequate; otherwise → referred.

## Run it

Open the notebook in Colab (badge above), choose **Runtime → Change runtime type → GPU**, then **Run all**. It downloads PanNuke and
Phikon-v2, runs every analysis and downloads a zip of all tables and figures (about 15–20 minutes on an A100). Set `SMOKE_TEST = True`
in the first cell for a one-minute dry run on synthetic images (no download, no real result).

Section 8b draws what the model reads on H&E: an exact split of each field's prediction into contributions of image patches,
shown over the H&E, and three test specimens with their estimate, interval and decision.

To rebuild the demo page from the notebook outputs: copy the new `specimen_predictions.csv`, `per_organ.csv` and `specimen_size.csv`
into `results/`, then run `python site/make_data.py && python site/build_site.py`.

## Repository

| Path | Content |
| --- | --- |
| `notebook/tumour_cell_fraction.ipynb` | the full analysis, self-contained for Colab |
| `results/` | outputs of the run reported above (per-specimen predictions, per-organ errors, summary tables) |
| `figures/` | figures of the talk |
| `docs/index.html` | the demo page, served by GitHub Pages |
| `site/` | source of the demo page and the scripts that build it |

## Limitations

Specimens are simulated by pooling fields of one organ, which may come from different slides; validation on whole slides against NGS
results is still needed. PanNuke has no slide identifiers, so a slide may contribute fields to more than one fold (the organ-held-out
analysis is the strict control). Interval coverage holds on average, not for every organ or laboratory. This is a research proof of
concept: not a medical device, not for clinical use.

## Licences

Code (`notebook/`, `site/*.py`, `site/template.html`): MIT, see `LICENSE`. PanNuke is distributed under CC BY-NC-SA 4.0, so material
derived from it (`results/`, `figures/`, `site/tiles/`, `site/data.json`, `docs/index.html`) is shared under the same licence, see
`DATA_LICENSE.md`.

## Authors

F. E. Colella¹, C. De Lellis¹, M. Aita¹, R. Frapolli², P. Longo³, A. S. Nigru³, R. Hussain³, S. L. Renne¹ ³

¹ Department of Biomedical Sciences, Humanitas University, Pieve Emanuele, Milan, Italy
² Department of Oncology, IRCCS Istituto di Ricerche Farmacologiche Mario Negri, Milan, Italy
³ Pathology Unit, IRCCS Humanitas Research Hospital, Rozzano, Milan, Italy

## References

- Gamper J, Koohbanani NA, Benes K, et al. PanNuke dataset extension, insights and baselines. arXiv:2003.10778.
- Filiot A, Jacob P, Mac Kain A, et al. Phikon-v2, a large and public feature extractor for biomarker prediction. arXiv:2409.09173.
- Dufraing K, van Krieken JH, De Hertogh G, et al. Neoplastic cell percentage estimation in tissue samples for molecular oncology:
  recommendations from a modified Delphi study. Histopathology 2019;75:312–319.
- Lhermitte B, Egele C, Weingertner N, et al. Adequately defining tumor cell proportion in tissue samples for molecular testing improves
  interobserver reproducibility of its assessment. Virchows Arch 2017;470:21–27.
