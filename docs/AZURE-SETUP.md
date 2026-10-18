# Azure setup — step by step (you run these; Claude never touches your account)

Verified 2026-10-19 on your Mac: `az` is installed and logged in to **Azure for Students**.
Policy allows only these regions: **centralindia, uaenorth, eastasia, indiasouthcentral, malaysiawest**.
Pick **centralindia** (closest to you). `Microsoft.Compute` is not registered yet.

## 1. Register the services (free, one time)
```bash
az provider register -n Microsoft.Compute --wait
az provider register -n Microsoft.Network --wait
az provider register -n Microsoft.Storage --wait
```

## 2. Check your CPU quota (decides the VM size) — tell Claude the output
```bash
az vm list-usage -l centralindia -o table | grep -Ei "Total Regional|DSv5|DASv5|DSv3|Standard D"
```
Total regional vCPUs ≥ 8 → use `Standard_D8s_v5`. Only 4–6 → use `Standard_D4s_v5` (slower first build).

## 3. Budget alert (before creating anything)
Portal → Cost Management → Budgets → Add: $60, alerts at 50/80/100% to your email.

## 4. Resource group + SSH key
```bash
az group create -n rg-sentinel -l centralindia
ssh-keygen -t ed25519 -f ~/.ssh/sentinel_azure -N ""
```

## 5. Create the VM (size fixed by your quota: 4 vCPU, 16 GB; no --zone flag, zones 1-2 are restricted)
```bash
az vm create -g rg-sentinel -n sentinel-vm -l centralindia \
  --image Canonical:ubuntu-24_04-lts:server:latest --size Standard_D4s_v4 \
  --admin-username nurul --ssh-key-values ~/.ssh/sentinel_azure.pub \
  --os-disk-size-gb 200 --storage-sku StandardSSD_LRS --public-ip-sku Standard
az vm auto-shutdown -g rg-sentinel -n sentinel-vm --time 1730   # 23:00 IST (UTC time), safety net
```
Then restrict SSH to your IP only (Portal → VM → Networking → rule for port 22 → Source = My IP).

## 6. Daily routine (the money rules)
```bash
az vm start -g rg-sentinel -n sentinel-vm          # begin work
az vm deallocate -g rg-sentinel -n sentinel-vm     # ALWAYS when done (plain shutdown still bills)
```
Add a line to `docs/COST-LEDGER.md` each time. Stopped VM still costs ~disk only (~$10–15/month for 200 GB).

## 7. When the project ends
`az group delete -n rg-sentinel` removes everything.
