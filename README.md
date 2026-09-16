# PRISMAS

[![Python 3.10+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**PRISMAS** (*Pipeline of Radiative Intensity Synthesis for Meshed Atmospheric Surfaces*; [Galán-Diéguez et al. 2026](https://ui.adsabs.harvard.edu/abs/2026arXiv260915331G/abstract)) is a high-performance Python pipeline that interfaces stellar atmosphere models with the **SPAMMS** framework (*Spectroscopic PAtch Model for Massive Stars*; [Abdul-Masih et al. 2020](https://ui.adsabs.harvard.edu/abs/2020A%26A...636A..59A/abstract)). 

By using the `synple` code ([Hubeny et al. 2021](https://ui.adsabs.harvard.edu/abs/2021arXiv210402829H/abstract)), PRISMAS automates the calculation of specific intensities and calibrated Eddington fluxes ($H_\lambda$) over user-defined wavelength ranges, spectral samplings ($\Delta\lambda$), and microturbulence values to construct massive, tailored synthetic grids.

---
<br>

## Table of Contents
- [1. Scientific Context](#1-scientific-context)
- [2. Overview and Features](#2-overview-and-features)
- [3. Prerequisites & Installation](#3-prerequisites--installation)
- [4. Command Line Arguments](#4-command-line-arguments)
- [5. Supported Stellar Atmosphere Models](#5-supported-stellar-atmosphere-models)
- [6. Linelists and Atomic Data Configuration](#6-linelists-and-atomic-data-configuration)
  - [6.1. Dataset Customization](#61-dataset-customization)
  - [6.2. Directory & Path Requirements](#62-directory--path-requirements)
- [7. Output Data Architecture](#7-output-data-architecture)
  - [7.1. Directory and File Naming Conventions](#71-directory-and-file-naming-conventions)
  - [7.2. Matrix and Vector Structures](#72-matrix-and-vector-structures)
  - [7.3. Dynamic Automated Metallicity Parsing](#73-dynamic-automated-metallicity-parsing)
- [8. How to Cite](#8-how-to-cite)
- [9. License](#9-license)
- [10. Authors and Contact](#10-authors-and-contact)
- [11. Project Links](#11-project-links)

---
<br>

## 1. Scientific Context

Accurate spectral synthesis for binary or rapidly rotating stars requires departures from spherical symmetry -- as rotation and multiplicity distort the stellar surface geometry. While the **SPAMMS** framework addresses the modelling of these surface distortions to build emergent integrated spectra, it relies entirely on pre-calculated specific intensity grids at different emergent angles.

**PRISMAS** addresses this computational challenge by providing a framework to synthesize custom intensity grids from LTE and non-LTE model atmospheres across a highly resolved angular grid ($\mu = \cos \theta$). The reference grids supported by PRISMAS are described in [Galán-Diéguez et al. 2026](https://ui.adsabs.harvard.edu/abs/2026arXiv260915331G/abstract):

* **LTE Regime**: Modeled using the **ATLAS9 Castelli & Kurucz** ([Castelli & Kurucz 2003](https://ui.adsabs.harvard.edu/abs/2003IAUS..210P.A20C/abstract)) and **Mészáros** ([Mészáros et al. 2012](https://ui.adsabs.harvard.edu/abs/2012AJ....144..120M/abstract)) grids.
* **Non-LTE Regime**: Modeled using the **OSTAR2002** ([Lanz & Hubeny 2003](https://ui.adsabs.harvard.edu/abs/2003ApJS..146..417L/abstract)) and **BSTAR2006** ([Lanz & Hubeny 2007](https://ui.adsabs.harvard.edu/abs/2007ApJS..169...83L/abstract)) TLUSTY grids.

<br>

> **Available pre-computed grids**<br>
> While this pipeline allows you to generate completely customized grids, the complete intensity grids described in [Galán-Diéguez et al. 2026](https://ui.adsabs.harvard.edu/abs/2026arXiv260915331G/abstract) have already been fully synthesized using the following technical specifications:
> * **Effective Temperature ($T_{\rm eff}$)**: Distributed across the parameter space (see figure below).
> * **Surface Gravity ($\log g$)**: Grid-dependent coverage (see figure below).
> * **Metallicity ($[M/H]$, $Z/Z_{\odot}$)**: Extended ranges detailed in Galán-Diéguez et al. (2026).
> * **Microturbulence ($v_{\rm mic}$)**: $1, 3, 5, \text{ and } 10\text{ km/s}$.
> * **Spectral Coverage**: $3000 \text{ to } 9000$ Å (UV to Optical).
> * **Spectral Sampling ($\Delta \lambda$)**: $0.01$ Å.
> * **Angular Resolution**: $101$ discrete emergent angles ($\mu$ values).
> 
> Due to the massive storage footprint of these grids, they are not publicly hosted. However, they are **available upon direct request to the authors**.

<br>
<p align="center">
  <img src="Figures/Grids.png" alt="PRISMAS Model Atmosphere Grids Mapping" width="650">
  <br>
  <em><b>Figure 1:</b> Distribution of stellar model atmospheres in the logg−Teff plane for the Kurucz and TLUSTY grids. Top panel: LTE-ATLAS9 grid from Castelli & Kurucz (2003). Green squares indicate models in the low-temperature regime, showing a sampling of ∆Teff = 250 K. Red circles represent high-temperature models with ∆Teff = 1000 K. Middle panel: Same as top panel but ATLAS9 grid computed by Mészáros et al. (2012) Orange diamonds display models in the middle-temperature regime with ∆Teff = 500 K. Bottom panel: non-LTE TLUSTY-based grid. Blue diamonds denote BSTAR2006 models with a temperature sampling of ∆Teff = 1000 K (Lanz & Hubeny 2007). Orange circles represent the OSTAR2002 grid with ∆Teff = 2500 K (Lanz & Hubeny 2003). Gray lines show the Geneva stellar evolution tracks at solar metallicity: dashed during the core hydrogen-burning phase, and solid when the hydrogen-helium burning is not active (Ekström et al. 2012).</em>
</p>

---
<br>

## 2. Overview and Features

**PRISMAS** is a high-performance wrapper around the `synple` spectral synthesis code (which uses `SYNSPEC`; [Hubeny et al. 2021](https://ui.adsabs.harvard.edu/abs/2021arXiv210402829H/abstract)). It automates parameter ingestion, runtime parallelization, high-resolution grid interpolations, and compressed asset storage.

### Key Capabilities
* **Broad Model Compatibility**: Handles diverse stellar grids, including ATLAS9 (Castelli & Kurucz, Mészáros) and TLUSTY (OSTAR2002, BSTAR2006).
* **Total Configuration Control**: Users can define custom wavelength ranges, spectral sampling, microturbulence, specific $\mu$-grids, and atomic/molecular linelists.
* **Dynamic Parameter Parsing:** Automatically decodes fundamental stellar parameters ($T_{\rm eff}$, $\log g$, $[M/H]$, $[\alpha/M]$, $[C/M]$) directly from input filenames using robust regular expressions and index slicing.
* **Smart Angular Resolution Recovery:** Handles sparse output grids seamlessly. If the execution encounters an intensity grid with $\mu<101$ points, it applies a multi-dimensional **Pchip (Piecewise Cubic Hermite Interpolating Polynomial)** curve fit across the wavelength spectrum to accurately reconstruct a 101-point angular grid.
* **Flexible Execution Modes:**
  * **Single Model Mode (`--opt 0`)**: Synthesis of a unique atmosphere profile.
  * **Multiprocessing Mode (`--opt 1`)**: Launches parallel works that use a user-defined CPU pool.
  * **HPC Scheduler Mode (`--opt 2`)**: Tailored structure for job-array environments on High-Performance Clusters.
* **Automated Memory Clean-up:** Organizes binary outputs, compresses them into `.tar.gz` structures to minimize disk overhead, and safely removes uncompressed footprint structures upon successful archival export.

---
<br>

## 3. Prerequisites & Installation

### Requirements
This pipeline has been developed and tested with **Python 3.10+** on Linux-based systems. The following Python packages are required:

* `numpy`
* `scipy`
* `synple`

The pipeline also uses several standard Python libraries included in the default Python installation:

* `argparse`
* `ast`
* `contextlib`
* `glob`
* `multiprocessing`
* `os`
* `platform`
* `re`
* `shutil`
* `sys`
* `time`

<br>

### Installing SYNPLE
The spectral synthesis is performed through **synple**. Please install and configure it following its official documentation, and ensure that all external dependencies are correctly available in your environment.

For optimal compatibility, we recommend using the dedicated **SYNPLE branch developed for PRISMAS**. This version computes the full set of **101 angular points** ($\mu = \cos\theta$) directly during the synthesis process, avoiding the need for the subsequent angular interpolation performed by PRISMAS.

<br>

### Verifying the Installation

To verify that all dependencies have been installed successfully, run:

```bash
python prismas.py --help
```

If the installation is successful, the pipeline should start by displaying:

```text
IMPORTING MODULES...
    Modules successfully imported. Running on node: <hostname>...
```

where `<hostname>` corresponds to the name of the machine on which the pipeline is being executed.

---
<br>

## 4. Command Line Arguments

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `--opt` | `str` | Yes | **0**: Default mode, **1**: Multiprocessing, **2**: HPC. |
| `--mode` | `str` | Yes | **KC**: Kurucz-Castelli, **KM**: Kurucz-Mészáros, **T**: TLUSTY. |
| `--modeldir`| `str` | Yes | Directory where the stellar models are stored. |
| `--model` | `str` | No | Model name (required only for opt 0 and 2). |
| `--numpydir`| `str` | Yes | Target directory for saving the generated .npy files. |
| `--wl` | `str` | Yes | Wavelength range in Amstrongs. Format `[wv_min,wv_max]` (no spaces). |
| `--vmic` | `str` | Yes | Microturbulence array in km/s. Format `[v1,v2,v3]` (no spaces). |
| `--dw` | `float` | Yes | Float value for wavelength sampling in Amstrongs. |
| `--linelist`| `str` | No | Custom linelists to use for computation (see details below). |
| `--ncpus` | `int` | No | Number of threads (required only for opt 1). |

<br>

### Running examples
The following examples illustrate how to run PRISMAS. 

1. **Before running** any of the commands below, make sure that the PRISMAS installation is finished, and that the required files have been installed as described in this document <u>(see Section 6)</u>. 
2. The commands should then be executed from the PRISMAS installation directory. They cover three common use cases: processing a single model, running multiple models in parallel using multiprocessing, and submitting a calculation to an HPC node.


#### - Single Model (Burros Mode)
```bash
python3 prismas.py --opt 0 --mode KC --modeldir ./Examples/kurucz_castelli/ --model m0.50t49000g4.5am05k2odfnew.dat --numpydir ./Examples/kurucz_castelli/results/ --wl [3000,5000] --vmic [2,5] --dw 0.01
```

#### - Batch Processing (Multiprocessing)
```bash
python3 prismas.py --opt 1 --mode T --modeldir ./Examples/tlusty/  --numpydir ./Examples/tlusty/results/ --wl [3000,5000] --vmic [1.0,5.0] --dw 0.1 --linelist [gfTLUSTYALL.dat] --ncpus 5
```

#### - HPC Node
```bash
python3 prismas.py --opt 2 --mode KC --modeldir ./Examples/kurucz_castelli/ --model m0.50t49000g4.5am05ak2odfnew.dat --numpydir ./Examples/kurucz_castelli/results/ --wl [3000,5000] --vmic [10] --dw 0.01
```

---
<br>

## 5. Supported Stellar Atmosphere Models
PRISMAS includes optimized ingestion algorithms matching the native formats of the major modern model grids:
* **ATLAS9 Grid of [Castelli & Kurucz 2003](https://ui.adsabs.harvard.edu/abs/2003IAUS..210P.A20C/abstract):** Input files typically end in `.dat`. Covers standard LTE configurations across O- to K-type star grids.
* **ATLAS9 Grid of [Mészáros et al. 2012](https://ui.adsabs.harvard.edu/abs/2012AJ....144..120M/abstract):** Synthesized using updated atomic/molecular data, with broad chemical enhancements. Files end in `.dat`.
* **TLUSTY Grid (OSTAR2002 / BSTAR2006; [Lanz & Hubeny 2003](https://ui.adsabs.harvard.edu/abs/2003ApJS..146..417L/abstract), [Lanz & Hubeny 2007](https://ui.adsabs.harvard.edu/abs/2007ApJS..169...83L/abstract)):** Detailed non-LTE grids designed for massive stars ($T_{\rm eff} \ge 15000\text{ K}$). Native files end with their respective extension code (`.5, .7, .nst`).

<br>

> Ready-to-use versions of these model grids are available through the project Google Drive. The corresponding link and access information are provided in Section 6.

---
<br>

## 6. Linelists and Atomic Data Configuration

Synthetic spectra accuracy is highly dependent on input atomic and molecular data. The necessary files for spectral synthesis are provided throught the `synple` installation and at the following link: [PRISMAS Storage Drive Link](https://drive.google.com/drive/folders/1E71P13RBQCG3491dKXH84opdKD8NEsp6?usp=sharing).

```
Drive/
│
├── atom_BS06.zip
├── atom_OS02.zip
├── gfTLUSTYALL.dat  
├── kuruczcastelli_models_all.zip
├── kuruczmeszaros_models_all.zip
├── TLUSTY_BSTAR06models_all.zip
└── TLUSTY_OSTAR02models_all.zip
```

<br>

### 6.1. Dataset Customization
#### - Atlas9 Models (Kurucz-Castelli & Mészáros)
For these models, `synple` incorporates the latest atomic parameters and linelist from [Allende Prieto et al. (2018)](https://ui.adsabs.harvard.edu/abs/2018A%26A...618A..25A/abstract).

* **Atomic/Molecular Data**: Includes updated EXOMOL data, including titanium oxide ($TiO$) and water ($H_2O$). These updates significantly improve the accuracy of molecular opacities, which are essential for the correct modeling of cool stars.
* **Linelist**: From Allende Prieto et al. (2018).

<br>

#### - TLUSTY Models (OSTAR2002 & BSTAR2006)
We provide the original atomic data and linelist from the OSTAR2002 and BSTAR2006 grids.

* **Atomic data**: Original datasets from [Lanz & Hubeny (2003)](https://ui.adsabs.harvard.edu/abs/2003ApJS..146..417L/abstract) and [Lanz & Hubeny (2007)](http://ui.adsabs.harvard.edu/abs/2007ApJS..169...83L/abstract).
* **Linelist**: The original TLUSTY linelist from the OSTAR2002 and BSTAR2006 grids (file `gfTLUSTYALL.dat`).

<br>

### 6.2. Directory & Path Requirements
To ensure execution without internal path failures, link files and folders exactly as follows:
```
synple/
│
├── data/                 <-- Atomic/Molecular files (Allende Prieto, 2018) [included in synple]
│
├── linelist/
│   ├── gfATOc.19.00      <-- Allende Prieto (2018) Linelist [included in synple]
│   ├── gfATOc.19.11            
│   ├── gfMOLsun.20.00
│   ├── gfMOLsun.20.11
│   ├── gfTiO.20.00
│   ├── gfTiO.20.11
│   ├── H2O-8.20.00
│   ├── H2O-8.20.11
│   └── gfTLUSTYALL.dat   <-- Move the downloaded TLUSTY linelist file here
│
└── (...)

prismas/
│
├── Examples/
├── Figures/
├── atom_BS06/           <-- Move the unzip TLUSTY atomic folders here
├── atom_OS02/
├── LICENSE
├── prismas.py
└── README.md

```

> [CRITICAL] The atomic TLUSTY folders `atom_BS06/` and `atom_OS02` must reside inside the primary installation root directory of `PRISMAS`. When invoking the TLUSTY linelist, append the runtime command `--linelist [gfTLUSTYALL.dat]`.

---
<br>

## 7. Output Data Architecture

### 7.1. Directory and File Naming Conventions

#### Folder Archives (`.tar.gz`)
* **Modes 0 & 1 (Kurucz grids):** `T{Teff}_G{logg}_M{Metallicity_String}_V{vmic}.tar.gz`
* **Modes 0 & 1 (TLUSTY grids):** `T{Teff}_G{logg}_Z{Metallicity_String}_V{vmic}.tar.gz`
* **Mode 2 (HPC Target):** `{trimmed_original_model_filename}.tar.gz`

#### Extracted Content Files (`.npy`)
The structure mirrors the folder convention above, appending an identity string type suffix:
* `..._wave.npy` — Linear 1D wavelength sequence array vector.
* `..._intens.npy` — 2D Specific intensity matrix.
* `..._contintens.npy` — 2D continuum specific intensity matrix.
* `..._flux.npy` — 1D integrated and calibrated Eddintong flux.
* `..._contflux.npy` — 1D continuum and calibrated Eddintong flux.

<br>

### 7.2. Matrix and Vector Structures
To preserve compatibility with SPAMMS, the intensity arrays are stored with transposed axes:

$$\text{Intensity Matrix Shape} = \big[ \text{Dimension}(\mu) \times \text{Dimension}(\lambda) \big]$$

where $\text{Dimension}(\mu) = 101$, with a regular spacing from $\mu=0.0$ up to $\mu=1.0$.

<br>

### 7.3. Dynamic Automated Metallicity Parsing
The pipeline relies on regular expressions and fixed string slicing matching standard filenames. If models are renamed arbitrarily, the parsing sequence will fail.

#### Kurucz-Castelli Format (`--mode KC`)
The pipeline reads the first five characters for metallicity base values, and evaluates character position index 19 to determine alpha enhancements:
* **Alpha enhanced:** Detects if character index 19 equals `'a'`. If present, it assigns `_ap0.400` ($[\alpha/\text{M}]=+0.4$). Otherwise, it assigns `_ap0.000` (solar abundance tracking ratios).
* **Sign convention**: p = + (positive); m = - (negative)
* **Metallicty string key:** `M[Sign][Value]_ap[AlphaValue]` (e.g., `Mm0.500_ap0.000`).

<br>

#### Kurucz-Mészáros Format (`--mode KM`)
* Similar to Krucz-Castelli format.
* Values are converted to decimals by parsing code integers and mapping them to quarter-dex fractional parameters via:

$$\text{Value} = \frac{\text{Round}(\text{Parsed Float} / 10.0 \times 4)}{4}$$

* **Metallicty string key:** Contains combined identifiers for metallicity and alpha+carbon enhacements (e.g., `Mm0.500_am0.250_cp0.000`).

<br>

#### TLUSTY Format (`--mode T`)
Decodes chemical compositions from TLUSTY alphabet prefixes, mapping them to metallicity values ($Z/Z_\odot$):

| Prefix (O-Stars) | Prefix (B-Stars) | Metallicity Value ($Z/Z_\odot$) |
| :---: | :---: | :---: |
| **C** | **BC** | 2.000 |
| **G** | **BG** | 1.000 |
| **L** | **BL** | 0.500 |
| **S** | **BS** | 0.200 |
| **T** | **BT** | 0.100 |
| **V** | **BV** | 0.032 |
| **W** | **BW** | 0.020 |
| **X** | **BX** | 0.010 |
| **Y** | — | 0.001 |
| **Z** | **BZ** | 0.000 |

---
<br>

## 8. How to Cite

If you use this pipeline or the generated spectral grids of [Galán-Diéguez et al. 2026](https://ui.adsabs.harvard.edu/abs/2026arXiv260915331G/abstract), please cite:

```bibtex
@ARTICLE{2026arXiv260915331G,
       author = {{Gal{\'a}n-Di{\'e}guez}, D. and {Abdul-Masih}, M. and {Allende Prieto}, C. and {Berlanas}, S.~R. and {Herrero}, A. and {Sana}, H.},
        title = "{SPAMMS: 3D spectroscopic modelling of stellar surfaces. II. Implementation of Kurucz and TLUSTY model atmospheres}",
      journal = {arXiv e-prints},
     keywords = {Solar and Stellar Astrophysics, Earth and Planetary Astrophysics},
         year = 2026,
        month = sep,
          eid = {arXiv:2609.15331},
        pages = {arXiv:2609.15331},
archivePrefix = {arXiv},
       eprint = {2609.15331},
 primaryClass = {astro-ph.SR},
       adsurl = {https://ui.adsabs.harvard.edu/abs/2026arXiv260915331G},
      adsnote = {Provided by the SAO/NASA Astrophysics Data System}
}
```

---
<br>

## 9. License
Copyright (c) 2026 DGalanDieguez

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

Any academic, scientific, or technical publication, presentation, or public
dissemination of results obtained in whole or in part through the use of this
Software must include a citation to the following work:

Galán-Diéguez, D., Abdul-Masih, M., Allende Prieto, C., Berlanas, S. R.,
Herrero, A., & Sana, H. 2026, arXiv e-prints, arXiv:2609.15331
(see Section 8 in README.md, for the full BibTeX entry).

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---
<br>

## 10. Authors and Contact

* **D. Galán-Diéguez** – *Lead Developer / Astrophysicist* – [dgalandieguez.astr@gmail.com](mailto:dgalandieguez.astr@gmail.com)
* **C. Allende-Prieto** – *Synple Developer / Astrophysicist* – [callende@iac.es](mailto:callende@iac.es)

---
<br>

## 11. Project Links

* **Personal website:** [dgalandieguez.com](https://dgalandieguez.com)
* **synple repository:** [https://github.com/callendeprieto/synple/tree/prismas](https://github.com/callendeprieto/synple/tree/prismas)