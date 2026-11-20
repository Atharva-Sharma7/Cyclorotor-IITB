#!/bin/bash
# One-time setup inside WSL Ubuntu 24.04.
# Installs OpenFOAM Foundation v14 at the exact build used for the production run (14-a4867fc914c1,
# package 20261008) and Gmsh 4.15.2 (Python) in its own environment at ~/cfd-venv.
set -e
sudo apt-get update
sudo apt-get install -y wget software-properties-common python3-venv unzip zip \
    libglu1-mesa libxcursor1 libxinerama1 libxft2 libxrender1
sudo sh -c "wget -O - https://dl.openfoam.org/gpg.key > /etc/apt/trusted.gpg.d/openfoam.asc"
sudo add-apt-repository -y http://dl.openfoam.org/ubuntu
sudo apt-get update
sudo apt-get install -y openfoam14=20261008 || {
  echo "WARNING: package 20261008 (build 14-a4867fc914c1) is no longer offered; installing the current openfoam14."
  echo "         Note the build printed below in the results; the runs stay valid but are on a newer v14 build."
  sudo apt-get install -y openfoam14; }
sudo apt-mark hold openfoam14          # keep the build fixed for the whole study
python3 -m venv ~/cfd-venv
~/cfd-venv/bin/pip install --upgrade pip > /dev/null
~/cfd-venv/bin/pip install gmsh==4.15.2
grep -q "openfoam14/etc/bashrc" ~/.bashrc || echo "source /opt/openfoam14/etc/bashrc" >> ~/.bashrc
source /opt/openfoam14/etc/bashrc
echo
echo "OpenFOAM: $(foamRun -help 2>&1 | grep -o 'Build: .*')   (expected: Build: 14-a4867fc914c1)"
echo "Gmsh:     $(~/cfd-venv/bin/python -c 'import gmsh; print(gmsh.__version__)')   (expected: 4.15.2)"
echo "CPU cores: $(nproc)"
echo "Setup done. Next: bash 2_make_cases.sh <path to the Cyclorotor-IITB folder>"
