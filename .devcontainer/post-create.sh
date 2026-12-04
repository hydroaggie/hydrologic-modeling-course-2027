#!/bin/bash
# Runs once after the Codespace is created.
# The pshuai/jupyter-ats-amd64 image has ATS, Jupyter, numpy and h5py, but not
# the plotting/analysis packages or the ATS Python tools, so install them here.
set -euo pipefail

python3 -m pip install --user --no-cache-dir \
    matplotlib scipy pandas xarray netCDF4 natsort hydroeval ipykernel

# ATS input-file tools: amanzi_xml ships with the Amanzi source in the image;
# ats_input_spec comes from GitHub.
python3 -m pip install --user --no-cache-dir -e "${AMANZI_SRC_DIR:-/home/amanzi_user/amanzi}/tools/amanzi_xml"
python3 -m pip install --user --no-cache-dir "git+https://github.com/ecoon/ats_input_spec.git"

# Jupyter kernel that VS Code notebooks pick up.
python3 -m ipykernel install --user --name ats --display-name "Python (ATS)"

# Make the ATS analysis utilities (ats_xdmf, parse_ats, ...) importable from
# any Python process, including notebook kernels.
echo "${ATS_SRC_DIR:-/home/amanzi_user/amanzi/src/physics/ats}/tools/utils" \
    > "$(python3 -m site --user-site)/ats_tools_utils.pth"
