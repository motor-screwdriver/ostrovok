#!/usr/bin/env bash
# Генерирует Dart-клиент (dart-dio + built_value) из contracts/openapi.yaml в packages/api_client.
# Сгенерированный код руками не правим: настройки — только здесь и в tool/openapi-generator.yaml.
#: см. contracts/CHANGE_REQUESTS.md (сломанное описание Condition.source_text).
# Evidence=JsonObject: у Evidence additionalProperties=true, dart-dio генерирует для него
#   некомпилируемый билдер в Observation; как JsonObject (Map) он читается без потерь.
set -euo pipefail
cd "$(dirname "$0")/../.."   # корень репозитория
IMAGE=openapitools/openapi-generator-cli:v7.17.0
OUT=frontend/packages/api_client
rm -rf "$OUT"
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/local" "$IMAGE" generate \
  -i /local/contracts/openapi.yaml -g dart-dio -o "/local/$OUT" \
  -c /local/frontend/tool/openapi-generator.yaml \
  --type-mappings Evidence=JsonObject >/dev/null
cd "$OUT"
flutter pub get >/dev/null
dart run build_runner build --delete-conflicting-outputs >/dev/null
echo "api_client сгенерирован: $OUT"
