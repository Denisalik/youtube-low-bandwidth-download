![Lint](https://github.com/Denisalik/youtube-low-bandwidth-download/actions/workflows/linter-ruff.yaml/badge.svg)
# Low-Bandwidth youtube downloader web application
Simple Web application that downloads youtube/twitch videos and shares with client them.

If you downloaded audio, you can extract text using eleven labs and download text in txt format aswell.
## Preparation
On the host create folders for volumes and add permissions for volume
```sh
mkdir data && cd data
mkdir files
mkdir sql
mkdir secrets && cd secrets && mkdir certbot && mkdir letsencrypt && cd ..
mkdir xray && cd xray && mkdir logs && touch config.json && cd ..
#put config.json configuration
cd ..
sudo chown -R 1000:1000 ./data/files
sudo chmod -R 755 ./data/files
```
Create password for basic auth.
```sh
echo "your-secret-password" > ./admin_password.txt
```
Create `.env` file with all tokens.
```sh
cp .env.example .env
#put ELEVEN_LABS_API_KEY and OPEN_ROUTER_API_KEY
vi .env
#or
nano .env
```
## Quick Start
Build containers and run them(you need to have docker buildx)
```sh
just start-dev
```
Or if you want to change secrets(admin_password.txt)
```sh
#locally
just docker-build-dev-no-cache
#with https on VDS
just docker-build-prod-no-cache
```
## SQL+files Deletion
If you need to have delete all sql+files
```sh
rm ./data/sql/database.db
rm ./data/files/*
```
## Important for other users.
For local development use `docker-compose-dev.yaml`

I am using nginx as gateway for my own VDS, so I have additional services there, like reverse proxy to openRouter + using https with my certificates and use nginx 1443 https port(because I already have 443 occupied) + xray-core.
## HTML minifier installation
Frontend uses long time compiling image with tool that is written in rust. For convenience it pushed into docker hub and frontend dockerfile uses image from docker hub. But if you need to recompile it.
```sh
cd frontend
docker build -f Dockerfile.base -t denisalik/rust-html-minifier-builder:1.88-alpine -t denisalik/rust-html-minifier-builder:latest .
docker login
docker push denisalik/rust-html-minifier-builder:1.88-alpine
docker push denisalik/rust-html-minifier-builder:latest
```
## HTTPS certificates:
```sh
#make frontend target: acme
docker compose up -d --build
docker compose run --rm certbot certonly --webroot -w /var/www/certbot -d yout-low-bandwidth-download-app.duckdns.org -d www.yout-low-bandwidth-download-app.duckdns.org --agree-tos -m <your-mail@mail_domain.extension> --no-eff-email
#after certificates are generated you can change back to
#target: production
```
Add cron certificate renewal:
```sh
#if no cron
sudo apt update && sudo apt install -y cron
crontab -e
#pass this(sunday at 3:00)
0 3 * * 0 cd ~/youtube-low-bandwidth-download && docker compose run --rm certbot renew --webroot -w /var/www/certbot --quiet && docker compose exec frontend nginx -s reload
# check if working
crontab -l
# list your current entries
sudo grep CRON /var/log/syslog
```

## Result
Check deployed version on [deployed site](https://yout-low-bandwidth-download-app.duckdns.org)
## Features
* Frontend doesn't use any css/js/frameworks ~1.5 KB(4399->1617 bytes gzipped)
* Frontend html is minified using rust-based minifier(minify-html)
* For downloading files it uses native browser without fetch blob.
* Nginx serves directly from ./data/files
* Nginx have configured for low bandwidth with full resume support and long timeout
* Nginx using http2+http3+quic with ssl support
* Backend uses a low-weight video format, ideally audio, to download files.
* Backend track state of the download
* Storing information about database of files backend uses sqlite3
* Cron every week at sunday to delete files at 4:00 and 3:00 to delete rows that were deleted as files previously at 4:00 everyday.
* Auto renewal of https certificates using cron.
## Test
Uses test Containers with volumes:
- ./data/files
- ./data/sql

it print data of all files for easy reading.
```sh
just test
``` 
It can be used for easy use for downloading urls, by adding new test, as volumes are not cleaned automatically.
## Linter
```sh
#oneliner
uv run ruff check . && uv run ruff format --check .
#format
uv run ruff check .
#autofix
uv run ruff check --fix .
#fix with checking(similar to git diff)
uv run ruff check --fix --unsafe-fixes .
#format (similar to black)
uv run ruff format --check .
#format fix
uv run ruff format .
```

### DOCS HELP
`https://yt-dlp-yt-dlp.mintlify.app/api/examples`

# TODO
- make curl cffi togglable for function and add dropdown for frontend to send this info
- add profiles and folders for them with docker compose file and use main docker compose file with include
- add nginx-dev, nginx-acme and nginx-prod profiles and divide code to respective branches
- add angie-dev and angie-prod profiles and change from nginx to angie `https://github.com/Akiyamov/xray-vps-setup/blob/main/install_xray.md`
- add caddy-dev and caddy-prod profiles and change from nginx to caddy `https://gist.github.com/Akiyamov/bf39613c8e38451e9eaa9fad22f4f40a`