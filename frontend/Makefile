.PHONY: lint test build-web build-apk run-android gen-api fixtures

lint:
	dart format --output=none --set-exit-if-changed lib test integration_test test_driver
	flutter analyze
	python3 ../scripts/check_size.py .

test:
	flutter test

# Статика для infra/web: WEB_DIST=frontend/build/web. API_BASE_URL=/ — тот же origin, nginx проксирует /api и /tiles.
# --no-web-resources-cdn: CanvasKit и шрифты с нашего сервера, а не с gstatic.com (меньше внешних зависимостей).
build-web:
	flutter build web --release --no-web-resources-cdn --dart-define=API_BASE_URL=/
	../infra/bundle.sh hash web > build/web/.src-hash  # из каких исходников собрано (make web, make bundle)

# Android-эмулятор видит хост как 10.0.2.2; приложение ходит в шлюз (nginx web :8080): /api, /basemap, /media.
ANDROID_API ?= http://10.0.2.2:8080

build-apk:
	flutter build apk --debug --dart-define=API_BASE_URL=$(ANDROID_API)

run-android:
	flutter run -d emulator --dart-define=API_BASE_URL=$(ANDROID_API)

gen-api:
	bash tool/gen_api.sh

fixtures:
	python3 tool/fixture_server.py 8001
