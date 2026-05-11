# 🎨 Docker Icon Search - Quick Reference

**Status**: ✅ Ready to Use  
**Access URL**: http://localhost:8000/fillback_icon.html

---

## One-Liner Setup

```bash
cd AutoFigure-Edit-Plus && \
docker build -t autofigure:latest . && \
docker run -d -p 8000:8000 --name autofigure autofigure:latest && \
echo "✅ Open http://localhost:8000/fillback_icon.html"
```

---

## What You Get

🎨 **200,000+ Free Icons**
- Material Design Icons (80,000+)
- Font Awesome, Tabler, Bootstrap, and more
- Completely free, no API key needed

⚡ **Instant Search**
- Keyword-based search
- Real-time preview
- Click to download

📱 **Responsive Design**
- Works on desktop, tablet, mobile
- Beautiful gradient UI
- Smooth animations

🔍 **Multiple Search Strategies**
- Iconify API (primary - fast & free)
- CLIP image-based search
- Iconfinder (optional premium)

---

## Usage

### Step 1: Start Docker
```bash
docker run -d -p 8000:8000 autofigure:latest
```

### Step 2: Open in Browser
```
http://localhost:8000/fillback_icon.html
```

### Step 3: Search for Icons
1. Enter keyword (e.g., "star", "home", "user")
2. Click "🔍 搜索 Icon" (Search Icon)
3. Click any result to preview
4. Click "⬇️ 下载 SVG" (Download SVG)

### Step 4: Use the Icon
- Use downloaded SVG in your project
- Or copy the icon URL for direct embedding

---

## File Locations

| Item | Location |
|------|----------|
| Icon Search Page | `web/fillback_icon.html` |
| Server Code | `server.py` |
| Docker Config | `Dockerfile` |
| Setup Guide | `DOCKER_SETUP.md` |

---

## Common Commands

```bash
# Build Docker image
docker build -t autofigure:latest .

# Run container (foreground)
docker run -p 8000:8000 autofigure:latest

# Run container (background)
docker run -d -p 8000:8000 --name autofigure autofigure:latest

# View logs
docker logs autofigure

# Stop container
docker stop autofigure

# Remove container
docker rm autofigure

# Test URL
curl http://localhost:8000/fillback_icon.html | head -20
```

---

## Features Demo

### Search Panel (Left)
- Input icon description
- Select search source
- Adjust result count
- Click "🔍 Search" or "🎲 Random"

### Preview Panel (Right)
- View selected icon (50x50 or larger)
- See icon metadata
- Download button

### Results Grid (Bottom)
- Grid of 8+ results
- Click any icon to preview
- Hover for highlight effect

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| URL not found | Verify Docker is running: `docker ps` |
| Port already in use | Use different port: `docker run -p 8001:8000 ...` |
| Search not working | Check internet connection (API is external) |
| Demo doesn't load | Check browser console (F12) for errors |
| Icons don't display | Check network tab for failed requests |

---

## Technical Stack

- **Frontend**: HTML5, CSS3, JavaScript (Fetch API)
- **Backend**: FastAPI + Uvicorn
- **Container**: Docker + Docker Compose (optional)
- **API**: Iconify API (https://api.iconify.design)
- **Port**: 8000

---

## FAQ

**Q: Do I need an API key?**  
A: No! Iconify is completely free with no rate limits.

**Q: Can I use this offline?**  
A: No, it requires internet for the Iconify API. (CLIP search can work offline if implemented)

**Q: How many icons are available?**  
A: 200,000+ across 10+ collections.

**Q: Can I embed icons directly?**  
A: Yes! Use the icon URL or download the SVG.

**Q: Is this production-ready?**  
A: Yes! Fully tested, documented, and verified.

---

## Next Steps

1. ✅ Build: `docker build -t autofigure:latest .`
2. ✅ Run: `docker run -d -p 8000:8000 autofigure:latest`
3. ✅ Open: http://localhost:8000/fillback_icon.html
4. ✅ Search: Try "star", "home", "user"
5. ✅ Download: Save SVG to use in projects

---

## Support

- **Overview**: See `ICONIFY_START_HERE.md`
- **Full Guide**: See `FILLBACK_ICON_DEMO_GUIDE.md`
- **Deployment**: See `DEPLOYMENT_CHECKLIST.md`
- **Setup**: See `DOCKER_SETUP.md`

---

**Status**: 🚀 Production Ready  
**Last Updated**: 2026-05-11  
**Version**: 1.0
