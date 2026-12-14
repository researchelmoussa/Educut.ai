#!/usr/bin/env bash
# Download all T1 PDFs from the Wolofal_AbjadNLP2027 Supabase project and
# upload them to a Google Drive folder, in one ANN_xx subfolder per annotator.
#
# Requirements: bash, curl, jq, rclone (configured with a Google Drive remote).
# Usage:
#   export SUPABASE_SERVICE_KEY='<service_role key>'   # Supabase > Settings > API
#   ./wolofal_t1_pdfs_to_drive.sh [rclone-remote-name]   # default remote: gdrive
set -euo pipefail

: "${SUPABASE_SERVICE_KEY:?Set SUPABASE_SERVICE_KEY first}"
REMOTE="${1:-gdrive}"
BASE="https://eknkdmesinkldvixqocz.supabase.co"
BUCKET="abjad-t1-pdfs"
DRIVE_FOLDER_ID="18F9AdI0DkRcmKC98tfN3TelSysUEpf_N"
OUT="${OUT_DIR:-./wolofal_t1_pdfs}"

mkdir -p "$OUT"

echo "Fetching PDF list..."
curl -fsS "$BASE/rest/v1/abjad_t1_pdfs?select=ann_id,file_name,storage_path,size_bytes&order=ann_id,id" \
  -H "apikey: $SUPABASE_SERVICE_KEY" -H "Authorization: Bearer $SUPABASE_SERVICE_KEY" > "$OUT/list.json"
total=$(jq length "$OUT/list.json")
echo "$total PDFs to download."

i=0
jq -c '.[]' "$OUT/list.json" | while read -r row; do
  i=$((i+1))
  ann=$(jq -r .ann_id <<<"$row")
  name=$(jq -r .file_name <<<"$row" | tr '/' '_')
  path=$(jq -r .storage_path <<<"$row")
  size=$(jq -r .size_bytes <<<"$row")
  dest="$OUT/$ann/$name"
  mkdir -p "$OUT/$ann"
  if [ -f "$dest" ] && [ "$(stat -c%s "$dest" 2>/dev/null || stat -f%z "$dest")" = "$size" ]; then
    echo "[$i/$total] skip $ann/$name"; continue
  fi
  echo "[$i/$total] $ann/$name"
  curl -fsS --retry 3 -o "$dest" "$BASE/storage/v1/object/$BUCKET/$path" \
    -H "apikey: $SUPABASE_SERVICE_KEY" -H "Authorization: Bearer $SUPABASE_SERVICE_KEY"
done

echo "Uploading to Google Drive folder $DRIVE_FOLDER_ID ..."
rclone copy "$OUT" "$REMOTE:" --drive-root-folder-id "$DRIVE_FOLDER_ID" \
  --exclude list.json --progress --transfers 4

echo "Done."
