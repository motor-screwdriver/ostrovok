.PHONY: lint test build-web build-apk run-android gen-api fixtures

lint:
	dart format --output=none --set-exit-if-changed lib test integration_test test_driver
	flutter analyze
	python3 ../scripts/check_size.py .

test:
	flutter test

# Статика для infra/web: WEB_DIST=frontend/build/web. API_BASE_URL=/ — тот же origin, nginx проксирует /api и /tiles.
build-web:
	flutter build web --release --dart-define=API_BASE_URL=/

# Android-эмулятор видит хост как 10.0.2.2 (подложка карты — nginx web на :8080 того же хоста).
ANDROID_API ?= http://10.0.2.2:8000

build-apk:
	flutter build apk --debug --dart-define=API_BASE_URL=$(ANDROID_API)

run-android:
	flutter run -d emulator --dart-define=API_BASE_URL=$(ANDROID_API)

gen-api:
	bash tool/gen_api.sh

fixtures:
	python3 tool/fixture_server.py 8001
