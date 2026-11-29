#!/bin/bash
# Install ESI OpenFOAM (openfoam.com) v2606 alongside OpenFOAM 14 (openfoam.org).
# Run inside Ubuntu WSL:   bash install_esi_openfoam.sh
# You will be asked for your Ubuntu sudo password.
set -e
VER=2606
ESI_BASHRC=/usr/lib/openfoam/openfoam${VER}/etc/bashrc

echo "==> Adding the official OpenFOAM (ESI/OpenCFD) apt repository"
curl -fsSL https://dl.openfoam.com/add-debian-repo.sh | sudo bash

echo "==> Installing openfoam${VER}-default (solvers, utilities, tutorials; ~1-2 GB)"
sudo apt-get install -y "openfoam${VER}-default"

# Both releases define the same variables, so only one may be loaded per shell.
# OpenFOAM 14 stays the default; 'of2606' switches a shell to ESI.
if ! grep -q "alias of${VER}=" ~/.bashrc; then
  cat >> ~/.bashrc <<EOF

# ESI OpenFOAM v${VER}: run 'of${VER}' in a new shell to use it instead of OpenFOAM 14
alias of${VER}='source ${ESI_BASHRC}'
EOF
  echo "==> Added 'of${VER}' alias to ~/.bashrc"
fi

echo "==> Verifying"
bash -c "source ${ESI_BASHRC} >/dev/null 2>&1; echo \"WM_PROJECT_VERSION=\$WM_PROJECT_VERSION\";
  for x in overPimpleDyMFoam simpleFoam pimpleFoam blockMesh snappyHexMesh surfaceFeatureExtract; do
    printf '  %-22s %s\n' \$x \"\$(command -v \$x || echo MISSING)\"; done"
echo "Done. ESI OpenFOAM v${VER} is installed."
