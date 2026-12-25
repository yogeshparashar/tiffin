#!/bin/sh
# Put one version of Tiffin into one environment. Usage: sh deploy.sh staging <commit id>
set -eu
environment=$1
tag=$(git rev-parse --verify "$2^{commit}")  # a short id becomes the full one

kubectl -n "$environment" apply -f "k8s/config-$environment.yaml"
sed "s/IMAGE_TAG/$tag/" k8s/tiffin.yaml | kubectl -n "$environment" apply -f -
kubectl -n "$environment" rollout status deployment/tiffin --timeout=180s
