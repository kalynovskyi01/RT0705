#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
    printf 'Usage: sh generate-api-certs.sh movies|users|web\n' >&2
    exit 2
fi

case "$1" in
    movies)
        server_ip=10.11.7.132
        cert_path=movies_service/nginx/certs
        ;;
    users)
        server_ip=10.11.7.133
        cert_path=users_service/nginx/certs
        ;;
    web)
        server_ip=10.11.7.131
        cert_path=web_service/nginx/certs
        ;;
    *)
        printf 'Usage: sh generate-api-certs.sh movies|users|web\n' >&2
        exit 2
        ;;
esac

if ! command -v openssl >/dev/null 2>&1; then
    printf 'OpenSSL is required to generate the certificate.\n' >&2
    exit 1
fi

repo_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cert_dir=$repo_dir/$cert_path
cert_file=$cert_dir/server.crt
key_file=$cert_dir/server.key

if [ -s "$cert_file" ] && [ -s "$key_file" ]; then
    printf 'Certificate already exists: %s\n' "$cert_dir"
    exit 0
fi

if [ -e "$cert_file" ] || [ -e "$key_file" ]; then
    printf 'A partial certificate exists in %s; remove it before retrying.\n' \
        "$cert_dir" >&2
    exit 1
fi

umask 077
mkdir -p "$cert_dir"
openssl req \
    -x509 \
    -nodes \
    -days 365 \
    -newkey rsa:2048 \
    -keyout "$key_file" \
    -out "$cert_file" \
    -subj "/CN=$server_ip" \
    -addext "subjectAltName=IP:$server_ip"

printf 'Created certificate and private key in %s\n' "$cert_dir"
