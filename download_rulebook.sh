#!/usr/bin/env bash
set -euo pipefail

RULES_PAGE="https://magic.wizards.com/en/rules"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT_DIR="${SCRIPT_DIR}/knowledge"
OUT_FILE="${OUT_DIR}/rulebook.txt"

mkdir -p "${OUT_DIR}"

# Pull the rules page and collect candidate TXT links whose filename contains
# "rules"/"Rules" (case-insensitive by character class).
html="$(wget -qO- "${RULES_PAGE}")"

link_candidates="$(printf '%s' "${html}" \
	| grep -Eoi 'href="[^"]*[Rr]ules[^"]*\.txt"|https?://[^"'"'"'<>[:space:]]*[Rr]ules[^"'"'"'<>[:space:]]*\.txt' \
	| sed -E 's/^href="([^"]+)"$/\1/' \
	| sed '/^$/d' \
	| sort -u \
	|| true)"

if [[ -z "${link_candidates}" ]]; then
	echo "ERROR: Could not find any [Rr]ules*.txt link on ${RULES_PAGE}" >&2
	exit 1
fi

normalize_url() {
	local url="$1"
	if [[ "${url}" == //* ]]; then
		printf 'https:%s\n' "${url}"
	elif [[ "${url}" == /* ]]; then
		printf 'https://magic.wizards.com%s\n' "${url}"
	elif [[ "${url}" =~ ^https?:// ]]; then
		printf '%s\n' "${url}"
	else
		printf 'https://magic.wizards.com/%s\n' "${url}"
	fi
}

best_url_raw="$(
	while IFS= read -r link; do
		url="$(normalize_url "${link}")"
		# Prefer the link with the newest 8-digit date if present; otherwise keep low priority.
		date_key="$(printf '%s' "${url}" | sed -nE 's/.*([0-9]{8})\.txt.*/\1/p')"
		[[ -z "${date_key}" ]] && date_key="00000000"
		printf '%s\t%s\n' "${date_key}" "${url}"
	done <<< "${link_candidates}" \
		| sort -r \
		| head -n1 \
		| cut -f2-
)"

if [[ -z "${best_url_raw}" ]]; then
	echo "ERROR: Failed to select a valid rules TXT link." >&2
	exit 1
fi

# HTML can contain literal spaces in href values; encode them for HTTP requests.
best_url="${best_url_raw// /%20}"

echo "Downloading: ${best_url}"
wget -q --tries=3 --timeout=20 -O "${OUT_FILE}" "${best_url}"
echo "Saved rules to ${OUT_FILE}"