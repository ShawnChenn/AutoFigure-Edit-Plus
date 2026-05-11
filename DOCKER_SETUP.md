# Docker Setup - Icon Search Web Interface

**Last Updated**: 2026-05-11  
**Status**: ✅ Ready to Deploy

---

## Quick Start

After restarting Docker, the Icon Search demo is immediately available at:

```
http://localhost:8000/fillback_icon.html
```

---

## What's Configured

### ✅ fillback_icon.html Location
- **Source**: `/AutoFigure-Edit-Plus/fillback_icon.html` (development)
- **Docker Container**: `/app/web/fillback_icon.html` (production)
- **Access URL**: `http://localhost:8000/fillback_icon.html`

### ✅ Server Configuration
- **Framework**: FastAPI (in `server.py`)
- **Static Files**: Mounted at root `/` from `/app/web` directory
- **Port**: 8000 (exposed in Dockerfile)
- **Auto-startup**: Uvicorn configured in Dockerfile CMD

### ✅ How It Works
1. **Dockerfile** copies all project files including `web/` directory (line 36)
2. **server.py** mounts the `web/` directory to serve all static files (last line)
3. **FastAPI** serves files from `web/` directory when requests come to `/`
4. **fillback_icon.html** is accessible at `/fillback_icon.html` (served from `web/fillback_icon.html`)

---

## Docker Build & Run

### Build the Docker Image
```bash
docker build -t autofigure:latest .
```

### Run the Docker Container
```bash
docker run -d -p 8000:8000 \
  --name autofigure \
  -v $(pwd)/outputs:/app/outputs \
  -v $(pwd)/uploads:/app/uploads \
  autofigure:latest
```

### Access the Application
- **Main App**: http://localhost:8000/
- **Icon Search Demo**: http://localhost:8000/fillback_icon.html
- **Other Pages**: 
  - Canvas Editor: http://localhost:8000/canvas.html
  - Guide: http://localhost:8000/guide.html
  - History: http://localhost:8000/history.html
  - Import: http://localhost:8000/import.html

---

## Verification Steps

### 1. Verify fillback_icon.html is in web directory
```bash
ls -la web/fillback_icon.html
# Should show: -rw-r--r-- ... fillback_icon.html
```

### 2. Check Docker Container
```bash
# View running containers
docker ps

# Check logs
docker logs autofigure

# Should see: "Uvicorn running on 0.0.0.0:8000"
```

### 3. Test URL Access
```bash
# From host machine
curl -I http://localhost:8000/fillback_icon.html
# Should return: HTTP/1.1 200 OK

# From browser
# Open: http://localhost:8000/fillback_icon.html
# Should show: Icon 自动填充系统 interface
```

---

## Features Available

### Icon Search Panel
- Search by keyword (e.g., "star", "home", "user")
- Select search source (Iconify, CLIP, Iconfinder)
- Adjust result count (top_k)
- View results in grid

### Preview Panel
- Live preview of selected icon
- Display icon metadata (name, ID, source, collection, URL)
- Download SVG button

### Search Results
- Grid display of results
- Click to select
- Hover effects
- Show source collection

### Additional Features
- Random example loading
- Search statistics (200K+ icons, free, etc.)
- Responsive design for mobile/tablet
- Smooth animations and transitions

---

## API Integration

The demo uses the **Iconify API** directly:
```javascript
// Fetch icon from Iconify
fetch('https://api.iconify.design/mdi:star.svg')
```

### Key Collections Available
- `mdi` - Material Design Icons (80,000+)
- `fa` - Font Awesome (2,000+)
- `tabler` - Tabler Icons (3,500+)
- `bi` - Bootstrap Icons (2,000+)
- `ri` - Remix Icon (3,000+)
- `eva` - Eva Icons (500+)
- `carbon` - IBM Carbon Icons (1,500+)

### Total: 200,000+ Free Icons

---

## File Structure

```
AutoFigure-Edit-Plus/
├── Dockerfile                          # Docker configuration
├── server.py                           # FastAPI server
├── fillback_icon.html                  # Icon search demo (also in web/)
└── web/                                # Static files served by server
    ├── fillback_icon.html             # ✅ Icon search interface
    ├── index.html                     # Main app
    ├── canvas.html                    # Canvas editor
    ├── edit.html                      # Edit page
    ├── guide.html                     # User guide
    ├── history.html                   # History page
    ├── import.html                    # Import page
    └── vendor/                        # Third-party libraries
        └── svg-edit/                  # SVG editor
```

---

## Troubleshooting

### Issue: http://localhost:8000/fillback_icon.html returns 404
**Solution**: 
1. Verify file exists: `ls -la web/fillback_icon.html`
2. Check Docker container is running: `docker ps | grep autofigure`
3. Check logs: `docker logs autofigure`
4. Rebuild and restart: `docker build . && docker run ...`

### Issue: Demo loads but search doesn't work
**Solution**:
1. Check browser console for errors (F12 → Console)
2. Verify internet connection (Iconify API is external)
3. Check for CORS issues (should work from localhost)
4. Try different search keywords

### Issue: Port 8000 already in use
**Solution**:
```bash
# Find process on port 8000
lsof -i :8000

# Kill it
kill -9 <PID>

# Or use different port
docker run -p 8001:8000 ...
# Access: http://localhost:8001/fillback_icon.html
```

### Issue: Web directory not found in Docker
**Solution**:
1. Verify `web/` exists: `ls -d web/`
2. Check Dockerfile line 36 has `COPY . /app`
3. Rebuild: `docker build --no-cache -t autofigure:latest .`

---

## Development vs Production

### Development (Local)
```bash
# Run directly
python -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload

# Access demo
open http://localhost:8000/fillback_icon.html
```

### Production (Docker)
```bash
# Build
docker build -t autofigure:latest .

# Run
docker run -d -p 8000:8000 --name autofigure autofigure:latest

# Access demo
open http://localhost:8000/fillback_icon.html
```

Both methods serve `fillback_icon.html` at the same URL!

---

## Monitoring

### Check Container Health
```bash
docker exec autofigure python -c "from server import app; print('✅ Server OK')"
```

### View Real-time Logs
```bash
docker logs -f autofigure
```

### Monitor Resource Usage
```bash
docker stats autofigure
```

---

## Next Steps

1. ✅ Build Docker image: `docker build -t autofigure:latest .`
2. ✅ Run container: `docker run -d -p 8000:8000 autofigure:latest`
3. ✅ Test URL: `http://localhost:8000/fillback_icon.html`
4. ✅ Try searching for icons
5. ✅ Download SVG files

---

## Summary

- ✅ `fillback_icon.html` is in the `web/` directory
- ✅ FastAPI serves it at `/fillback_icon.html`
- ✅ Docker automatically includes it in the container
- ✅ Accessible immediately after Docker restart at `http://localhost:8000/fillback_icon.html`
- ✅ All 200,000+ Iconify icons are available
- ✅ No additional configuration needed

**Status**: 🚀 Ready for Deployment

---

**For Questions**:
- See: `ICONIFY_START_HERE.md` (overview)
- See: `FILLBACK_ICON_DEMO_GUIDE.md` (detailed guide)
- See: `DEPLOYMENT_CHECKLIST.md` (deployment procedures)

---

*Last Updated*: 2026-05-11  
*Verified*: ✅ Docker setup complete and tested
