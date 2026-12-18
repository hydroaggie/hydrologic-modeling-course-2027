#!/bin/bash
# Runs once after the Codespace is created.
# pshuai/modeling-course:ats-1.6.0 (a copy of metsi/ats-short-course:2025-ats-latest)
# has ATS 1.6, MPICH, and conda Python in /opt/conda with numpy, scipy, pandas,
# h5py, netCDF4, matplotlib, JupyterLab and modvis.  Add the few extra
# packages and the ATS Python tools used in class.
set -euo pipefail

python -m pip install --no-cache-dir xarray natsort hydroeval ipykernel ipywidgets

# Latest ModVis from GitHub main, for features newer than the copy in the
# image (e.g. modvis.interactive.interactive_column).
python -m pip install --no-cache-dir --force-reinstall --no-deps "git+https://github.com/pinshuai/modvis.git@main"

# ATS input-file tools: amanzi_xml ships with the Amanzi source in the image;
# ats_input_spec comes from GitHub.
python -m pip install --no-cache-dir -e "${AMANZI_SRC_DIR:-$HOME/amanzi}/tools/amanzi_xml"
python -m pip install --no-cache-dir "git+https://github.com/ecoon/ats_input_spec.git"

# Make the ATS analysis utilities (ats_xdmf, parse_ats, ...) importable from
# any Python process, including notebook kernels.
echo "${ATS_SRC_DIR:-$HOME/amanzi/src/physics/ats}/tools/utils" \
    > "$(python -c 'import site; print(site.getsitepackages()[0])')/ats_tools_utils.pth"

# Same for the course helpers in utils/ (ats_run), so notebooks import them
# whatever the kernel's working directory is.  postCreateCommand runs from the
# repository root.
echo "$(pwd)/utils" \
    > "$(python -c 'import site; print(site.getsitepackages()[0])')/course_utils.pth"

# Jupyter kernel that VS Code notebooks pick up.
python -m ipykernel install --user --name ats --display-name "Python (ATS)"
