#!/bin/bash
# One-time setup of a fresh Ubuntu 24.04 x86-64 cloud VM for the cyclo2d CFD cases (OpenFOAM Foundation v14, as on the
# laptop). Run on the VM: bash setup_vm.sh
set -e
sudo sh -c "wget -qO - https://dl.openfoam.org/gpg.key > /etc/apt/trusted.gpg.d/openfoam.asc"
sudo add-apt-repository -y http://dl.openfoam.org/ubuntu
sudo apt-get update -q
sudo apt-get install -y -q openfoam14 python3
grep -q openfoam14 ~/.bashrc || echo "source /opt/openfoam14/etc/bashrc" >> ~/.bashrc
source /opt/openfoam14/etc/bashrc && foamRun -help > /dev/null && echo "OpenFOAM 14 OK, $(nproc) vCPUs"
