# Общая часть прокси к Wikimedia (include из nginx.conf): TLS с SNI, свой User-Agent (политика Wikimedia),
# год в дисковом кэше, при сбое Commons — старая копия.
proxy_ssl_server_name on;
proxy_set_header Host $wm;
proxy_set_header User-Agent "OdinStepHackathonBot/0.1 (hackathon prototype; https://github.com/motor-screwdriver/ostrovok)";
proxy_set_header Cookie "";
proxy_connect_timeout 5s;
proxy_read_timeout 30s;
proxy_cache media;
proxy_cache_valid 200 365d;
proxy_cache_valid 404 1h;
proxy_ignore_headers Cache-Control Expires Set-Cookie Vary;
proxy_hide_header Cache-Control;
proxy_hide_header Set-Cookie;
proxy_hide_header X-Cache;  # свой X-Cache, а не кэша Wikimedia
add_header Cache-Control "public, max-age=31536000, immutable" always;
add_header X-Cache $upstream_cache_status always;
