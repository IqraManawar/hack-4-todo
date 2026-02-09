# Docker Desktop Installation for WSL

Since you're running WSL, you need **Docker Desktop for Windows** to use Kubernetes with Minikube.

## Installation Steps

### 1. Download Docker Desktop

Download Docker Desktop from: **https://www.docker.com/products/docker-desktop**

Or direct download: **https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe**

### 2. Install Docker Desktop

1. Run the Docker Desktop Installer.exe
2. During installation, ensure **"Use WSL 2 instead of Hyper-V"** is checked
3. Complete the installation
4. Restart your computer if prompted

### 3. Enable WSL Integration

After installation:

1. **Start Docker Desktop** (search for "Docker Desktop" in Windows Start menu)
2. Wait for Docker to start (the whale icon in system tray should stop animating)
3. Click the Docker Desktop icon in the system tray
4. Go to **Settings** (gear icon)
5. Navigate to **Resources → WSL Integration**
6. Enable integration for your WSL distro:
   - Toggle **"Enable integration with my default WSL distro"** ON
   - If you see your specific distro listed (e.g., Ubuntu), toggle it ON too
7. Click **"Apply & Restart"**

### 4. Verify Installation

After Docker Desktop restarts, open your WSL terminal and run:

```bash
docker --version
docker ps
```

You should see Docker version information and an empty container list (no errors).

## Troubleshooting

### Issue: "docker: command not found" in WSL

**Solution:**
1. Make sure Docker Desktop is running (check Windows system tray)
2. Verify WSL integration is enabled in Docker Desktop settings
3. Restart your WSL terminal: `wsl --shutdown` in PowerShell, then reopen WSL

### Issue: "Cannot connect to the Docker daemon"

**Solution:**
1. Ensure Docker Desktop is running
2. Check Docker Desktop settings → General → "Use the WSL 2 based engine" is checked
3. Restart Docker Desktop

### Issue: Docker Desktop won't start

**Solution:**
1. Enable WSL 2: Run in PowerShell (admin):
   ```powershell
   wsl --set-default-version 2
   ```
2. Enable Virtualization in BIOS if needed
3. Install WSL 2 kernel update: https://aka.ms/wsl2kernel

## After Docker Installation

Once Docker is running, you can deploy your application:

```bash
cd "/mnt/e/hack-4 todo"
./deploy.sh
```

The deployment script will:
1. Start Minikube with Docker driver
2. Build container images
3. Deploy to Kubernetes
4. Configure access via http://todo.local

## Alternative: Run Without Kubernetes

If you don't want to set up Kubernetes right now, you can run the application locally:

### Option 1: Docker Compose (requires Docker Desktop)

```bash
docker-compose up
# Access: http://localhost:3000
```

### Option 2: Local Development (no Docker needed)

**Backend:**
```bash
cd backend
source venv-linux/bin/activate
uvicorn app.main:app --reload
# Access: http://localhost:8000
```

**Frontend (separate terminal):**
```bash
cd frontend
npm run dev
# Access: http://localhost:3000
```

---

## Quick Reference

| Requirement | Status |
|------------|--------|
| kubectl | ✅ Installed (v1.35.0) |
| minikube | ✅ Installed (v1.38.0) |
| helm | ✅ Installed (v3.20.0) |
| Docker Desktop | ⚠️ **Needs Installation** |

**Next step:** Install Docker Desktop for Windows, then run `./deploy.sh`
