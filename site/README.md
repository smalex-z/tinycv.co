# tinycv.co

Static site served by Gopher's Caddy on router.tinycv.co.

- Site files go to `/srv/tinycv/` (everything except `deploy/` and this file).
- `deploy/tinycv.caddy`: site block in the custom section of `/etc/gopher/caddy/Caddyfile`.
- `deploy/admin-server.py` + `.service`: resume uploader, installed at `/opt/tinycv-admin/`.
  The password hash is in `/etc/tinycv-admin.env` on the server, not in this repo.
- The resume is uploaded at `/admin/` and stored in `/srv/tinycv-data/`, not in this repo.
