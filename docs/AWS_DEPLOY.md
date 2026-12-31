# InvoiceLens — AWS EC2 Deployment (PuTTY + WinSCP)

> Verified code/config; AWS steps require your own AWS account. Free Tier (12 months):
> `t3.micro` / `t2.micro` (1 vCPU, 1 GB RAM), 30 GB EBS, 750 hours/month.
> **On EC2 your `invoices.json` and `vendor_templates.json` live on EBS and survive restarts,
> so Supabase is optional** (local JSON fallback works; add Supabase later only if you want a
> managed database).

## 1. Launch the EC2 instance (AWS Console)

1. **EC2 → Launch instance**
   - Name: `invoicelens`
   - AMI: **Ubuntu 24.04 LTS** (or 22.04 LTS), 64-bit x86
   - Instance type: **t3.micro** (Free Tier eligible)
   - Key pair: create new → download `invoicelens-key.pem` (keep it safe)
   - Storage: 20–30 GB gp3
   - Security group inbound rules:
     | Port | Source | Why |
     |---|---|---|
     | 22 (SSH) | **My IP** | PuTTY / WinSCP only from your laptop |
     | 80 (HTTP) | Anywhere | Public app URL |
     | 443 (HTTPS) | Anywhere | Only if you attach a domain + SSL later |
   - Launch, then copy the **Public IPv4 address** (e.g. `13.201.x.x`).

## 2. Convert key for PuTTY / WinSCP

1. Open **PuTTYgen** → *Conversions → Import key* → select `invoicelens-key.pem`.
2. *Save private key* → `invoicelens-key.ppk` (no passphrase needed for a demo).
3. **PuTTY**: Host name `ubuntu@<PUBLIC_IP>` → Connection → SSH → Auth → Private key file = `.ppk` → Open → accept host key.
4. **WinSCP**: File protocol **SFTP**, Host name `<PUBLIC_IP>`, User name `ubuntu`, Private key = `.ppk` → Login.

## 3. Upload the frontend build (WinSCP)

On your laptop (already built):
```
cd D:\DataScience-Project\frontend
npm run build
```
In WinSCP, create folder `/home/ubuntu/invoicelens/frontend` and drag your local
`frontend\dist` folder into it, so the server has `/home/ubuntu/invoicelens/frontend/dist/index.html`.

*(The backend source is pulled automatically from the public GitHub repo by the script — no need
to upload `backend/` manually. If you prefer WinSCP, upload the whole `backend/` folder instead.)*

## 4. Run the one-shot setup (PuTTY)

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/Vivek-01-Jais/invoicelens/main/deploy/aws_ubuntu_setup.sh)
```
or, if you uploaded the repo via WinSCP (strip Windows CRLF line endings first):
```bash
sed -i 's/\r$//' ~/invoicelens/deploy/aws_ubuntu_setup.sh
bash ~/invoicelens/deploy/aws_ubuntu_setup.sh
```

The script installs Tesseract 5 + Hindi (`eng+hin`), Python venv + `requirements.txt`, creates a
systemd service for `uvicorn`, copies `frontend/dist` to `/var/www/invoicelens`, and configures
Nginx (port 80: static UI + `/api` reverse proxy to `127.0.0.1:8000`).

## 5. Open the app

**http://<EC2-public-IP>/** — you should see the InvoiceLens Dashboard.
Health check: **http://<EC2-public-IP>/health** → `{"status":"ok","service":"InvoiceLens"}`.

## 6. Useful commands (PuTTY)

```bash
sudo systemctl status invoicelens          # backend status
sudo journalctl -u invoicelens -n 50       # backend logs
sudo systemctl restart invoicelens         # restart backend
git -C ~/invoicelens pull && bash ~/invoicelens/deploy/aws_ubuntu_setup.sh   # update deploy
cat ~/invoicelens/backend/app/data/invoices.json   # saved invoices (local JSON mode)
```

## Optional: Supabase with EC2

If you also want Supabase (managed Postgres + storage):
1. Create a free Supabase project → SQL editor → run `database/schema.sql`.
2. In PuTTY: `nano ~/invoicelens/backend/.env`, set `SUPABASE_URL` and `SUPABASE_KEY`
   (**service_role** key, server-side only).
3. Add to the systemd unit's `[Service]` (or set in `.env` loaded by the service):
   `Environment=SUPABASE_URL=...` / `Environment=SUPABASE_KEY=...`, then
   `sudo systemctl daemon-reload && sudo systemctl restart invoicelens`.
4. `store.py` and `rag.py` automatically use Supabase when both variables are set, with local JSON
   fallback otherwise.

## Cost & cleanup (important)

- Free Tier covers `t3.micro` for 12 months from account creation (750 hrs/month); after that
  ~$8–10/month. **Stop or terminate the instance after the viva** to avoid charges.
- Never leave port 22 open to `0.0.0.0/0` — keep it restricted to *My IP*.
