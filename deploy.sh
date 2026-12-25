#!/bin/sh
# Put one version of Tiffin into one environment. Usage: sh deploy.sh staging <commit id>
# IMAGE is the image's name without the tag. The pipeline sets it.
set -eu
environment=$1
tag=$(git rev-parse --verify "$2^{commit}")  # a short id becomes the full one
image=${IMAGE:?set IMAGE, for example ghcr.io/your-name/tiffin}

kubectl -n "$environment" apply -f "k8s/config-$environment.yaml"
sed "s|IMAGE_NAME|$image|; s|IMAGE_TAG|$tag|" k8s/tiffin.yaml | kubectl -n "$environment" apply -f -
kubectl -n "$environment" rollout status deployment/tiffin --timeout=180s
