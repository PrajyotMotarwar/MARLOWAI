"""Static Multi-Page Creative Portfolio & Showcase Generator for Marlow AI."""

from typing import Dict, Any


def get_portfolio_models() -> str:
    return '''"""Pydantic schemas for Static Portfolio Inquiry and Showcase Data."""

from typing import Optional, List
from pydantic import BaseModel, Field
import time


class ContactInquiry(BaseModel):
    name: str = Field(..., min_length=2)
    email: str
    project_type: str = "Commercial Photography"
    budget: str = "$3,000 - $5,000"
    message: str = Field(..., min_length=10)
    submitted_at: int = Field(default_factory=lambda: int(time.time()))


class PortfolioInquiryStore:
    def __init__(self):
        self.inquiries: List[ContactInquiry] = []

    def add_inquiry(self, inquiry: ContactInquiry) -> ContactInquiry:
        self.inquiries.append(inquiry)
        return inquiry

    def list_inquiries(self) -> List[ContactInquiry]:
        return self.inquiries


inquiry_store = PortfolioInquiryStore()
'''


def get_portfolio_app(project_name: str) -> str:
    return f'''"""FastAPI Static Web Server & Inquiries Handler for {project_name}."""

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.models import ContactInquiry, inquiry_store

app = FastAPI(
    title="{project_name} Showcase",
    description="Static multi-page creative showcase and portfolio site",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {{"status": "healthy", "service": "{project_name}", "mode": "static"}}


@app.post("/api/contact", response_model=ContactInquiry, status_code=201)
def submit_inquiry(inquiry: ContactInquiry):
    return inquiry_store.add_inquiry(inquiry)


@app.get("/api/inquiries")
def list_inquiries():
    return inquiry_store.list_inquiries()


static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.app:app", host="0.0.0.0", port=8000, reload=True)
'''


def get_portfolio_client() -> str:
    return '''"""Python Client SDK for Portfolio Inquiries."""

from typing import Dict, Any, List
import requests


class PortfolioClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")

    def submit_inquiry(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        res = requests.post(f"{self.base_url}/api/contact", json=payload, timeout=5)
        res.raise_for_status()
        return res.json()

    def get_inquiries(self) -> List[Dict[str, Any]]:
        res = requests.get(f"{self.base_url}/api/inquiries", timeout=5)
        res.raise_for_status()
        return res.json()
'''


def get_portfolio_tests() -> str:
    return '''"""Automated Pytest Suite for Static Portfolio Site."""

from pathlib import Path
import pytest
from starlette.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["mode"] == "static"


def test_contact_inquiry_submission(client):
    payload = {
        "name": "Elena Rostova",
        "email": "elena@vogue.com",
        "project_type": "Editorial & Lookbook",
        "budget": "$5,000 - $10,000",
        "message": "We would love to commission your studio for our Autumn 2026 collection."
    }
    res = client.post("/api/contact", json=payload)
    assert res.status_code == 201
    assert res.json()["name"] == payload["name"]

    inq_res = client.get("/api/inquiries")
    assert inq_res.status_code == 200
    assert len(inq_res.json()) >= 1


def test_static_files_exist():
    static_dir = Path("src/static")
    required = ["index.html", "about.html", "portfolio.html", "services.html", "contact.html", "styles.css"]
    for f in required:
        file_path = static_dir / f
        assert file_path.exists(), f"Static page {f} must exist"
'''


def _render_sidebar(project_name: str, active_page: str) -> str:
    pages = [
        ("index.html", "✨", "Featured", "Selected Works & Highlights"),
        ("about.html", "👤", "About", "Biography & Philosophy"),
        ("portfolio.html", "🎨", "Gallery", "Filterable Visual Archive"),
        ("services.html", "💼", "Services", "Commission Packages & Rates"),
        ("contact.html", "✉️", "Contact", "Direct Booking & Inquiry"),
    ]
    links = []
    for href, icon, label, full_title in pages:
        cls = "nav-link active" if href == active_page else "nav-link"
        links.append(f'<a href="{href}" class="{cls}" title="{full_title}"><span>{icon}</span> <span>{label}</span></a>')
    links_html = "\n            ".join(links)

    return f"""
    <aside>
        <div class="brand">
            <div class="brand-logo">A</div>
            <div class="brand-text">
                <h1>{project_name}</h1>
                <p>Creative Studio</p>
            </div>
        </div>
        <nav>
            {links_html}
        </nav>
        <div class="nav-divider"></div>
        <div class="page-indicator">
            🌐 Static Multi-Page<br/>
            <span style="font-size:10px; opacity:0.8;">Page: {active_page}</span>
        </div>
    </aside>
"""


def get_portfolio_css() -> str:
    return """/* Sleek Dark-Mode Creative Portfolio Design System */
:root {
    --primary: #F43F5E;
    --primary-hover: #E11D48;
    --accent: #8B5CF6;
    --bg: #09090B;
    --card: #18181B;
    --border: #27272A;
    --text: #FAFAFA;
    --text-muted: #A1A1AA;
    --emerald: #10B981;
    --shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.7);
}

* { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
body { background: var(--bg); color: var(--text); display: flex; min-height: 100vh; }

aside {
    width: 250px;
    background: #000000;
    border-right: 1px solid var(--border);
    padding: 24px 18px;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
}

.brand { display: flex; align-items: center; gap: 12px; margin-bottom: 28px; }
.brand-logo {
    width: 40px; height: 40px; border-radius: 12px; background: linear-gradient(135deg, var(--primary), var(--accent));
    display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 20px; color: #fff;
    box-shadow: 0 4px 14px rgba(244, 63, 94, 0.4);
}
.brand-text h1 { font-size: 15px; font-weight: 800; color: #fff; }
.brand-text p { font-size: 10px; color: var(--accent); text-transform: uppercase; font-weight: 700; }

nav { display: flex; flex-direction: column; gap: 6px; }
.nav-link {
    display: flex; align-items: center; gap: 12px; padding: 10px 14px; border-radius: 10px;
    color: var(--text-muted); text-decoration: none; font-size: 13px; font-weight: 600; transition: all 0.2s;
}
.nav-link:hover { background: rgba(244, 63, 94, 0.12); color: #fff; }
.nav-link.active { background: var(--primary); color: #fff; box-shadow: 0 4px 14px rgba(244, 63, 94, 0.35); }

.nav-divider { height: 1px; background: var(--border); margin: 16px 0; }
.page-indicator {
    margin-top: auto; padding: 10px 12px; border-radius: 8px; background: rgba(139, 92, 246, 0.1);
    border: 1px solid rgba(139, 92, 246, 0.25); color: var(--accent); font-size: 11px; text-align: center; font-weight: 600;
}

main { flex: 1; padding: 36px 44px; overflow-y: auto; max-width: 1400px; }
header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 32px; flex-wrap: wrap; gap: 16px; }
.header-title h2 { font-size: 28px; font-weight: 800; color: #fff; letter-spacing: -0.5px; }
.header-title p { font-size: 14px; color: var(--text-muted); margin-top: 4px; }

.btn {
    display: inline-flex; align-items: center; gap: 8px; padding: 10px 20px; border-radius: 10px;
    font-size: 13px; font-weight: 600; border: none; cursor: pointer; transition: all 0.2s;
}
.btn-primary { background: var(--primary); color: #fff; }
.btn-primary:hover { background: var(--primary-hover); transform: translateY(-1px); }
.btn-outline { background: transparent; border: 1px solid var(--border); color: var(--text); }
.btn-outline:hover { background: rgba(255,255,255,0.05); border-color: var(--primary); }

/* Gallery */
.gallery-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 24px; margin-top: 24px; }
.gallery-item {
    background: var(--card); border: 1px solid var(--border); border-radius: 18px; overflow: hidden;
    transition: transform 0.3s, border-color 0.3s;
}
.gallery-item:hover { transform: translateY(-5px); border-color: var(--primary); }
.gallery-img { width: 100%; height: 240px; object-fit: cover; }
.gallery-body { padding: 20px; }
.gallery-cat { font-size: 11px; font-weight: 700; color: var(--accent); text-transform: uppercase; margin-bottom: 4px; }
.gallery-title { font-size: 17px; font-weight: 700; color: #fff; margin-bottom: 6px; }
.gallery-desc { font-size: 13px; color: var(--text-muted); line-height: 1.5; }

/* Content Cards */
.content-card { background: var(--card); border: 1px solid var(--border); border-radius: 18px; padding: 28px; box-shadow: var(--shadow); margin-bottom: 24px; }
"""


def get_portfolio_pages(project_name: str, requirements_prompt: str) -> Dict[str, str]:
    """Generate all 5 static portfolio pages + CSS + JS."""
    title = project_name or "Aura Creative Studio"
    sidebar_index = _render_sidebar(title, "index.html")
    sidebar_about = _render_sidebar(title, "about.html")
    sidebar_portfolio = _render_sidebar(title, "portfolio.html")
    sidebar_services = _render_sidebar(title, "services.html")
    sidebar_contact = _render_sidebar(title, "contact.html")

    index_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Visual Direction &amp; Photography</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_index}
    <main>
        <header>
            <div class="header-title">
                <h2>Crafting Timeless Visual Narratives</h2>
                <p>Award-winning editorial photography, creative art direction, and brand identity</p>
            </div>
            <div>
                <a href="contact.html" class="btn btn-primary">Book a Commission &rarr;</a>
            </div>
        </header>

        <div class="content-card" style="background:linear-gradient(135deg, rgba(244,63,94,0.15), rgba(139,92,246,0.15)); border-color:rgba(244,63,94,0.3);">
            <span style="font-size:12px; font-weight:700; color:var(--primary); text-transform:uppercase;">Vision Statement</span>
            <h1 style="font-size:32px; font-weight:800; margin:12px 0; line-height:1.2;">"We capture the raw soul of human design, natural landscapes, and avant-garde fashion."</h1>
            <p style="color:var(--text-muted); font-size:14px; max-width:700px; line-height:1.6;">Based in Tokyo &amp; New York. Collaborating worldwide with editorial houses, architects, and luxury fashion ateliers.</p>
        </div>

        <h3 style="font-size:20px; font-weight:800; margin:28px 0 16px;">Selected Works (2026 Archive)</h3>
        <div class="gallery-grid">
            <div class="gallery-item">
                <img class="gallery-img" src="https://images.unsplash.com/photo-1534528741775-53994a69daeb" alt="Vogue Editorial" />
                <div class="gallery-body">
                    <div class="gallery-cat">Editorial &amp; Fashion</div>
                    <div class="gallery-title">Echoes of Kyoto</div>
                    <div class="gallery-desc">Contemporary silk kimono editorial captured on medium format film for Vogue International.</div>
                </div>
            </div>
            <div class="gallery-item">
                <img class="gallery-img" src="https://images.unsplash.com/photo-1513694203232-719a280e022f" alt="Architecture" />
                <div class="gallery-body">
                    <div class="gallery-cat">Architecture &amp; Spatial</div>
                    <div class="gallery-title">Monolith in the Pines</div>
                    <div class="gallery-desc">Brutalist concrete retreat in Nagano Prefecture. Architectural digest feature.</div>
                </div>
            </div>
            <div class="gallery-item">
                <img class="gallery-img" src="https://images.unsplash.com/photo-1509198397868-475647b2a1e5" alt="Fine Art" />
                <div class="gallery-body">
                    <div class="gallery-cat">Fine Art</div>
                    <div class="gallery-title">Shadows &amp; Solitude</div>
                    <div class="gallery-desc">Limited edition silver gelatin print series exploring Scandinavian winter light.</div>
                </div>
            </div>
        </div>
    </main>
</body>
</html>"""

    about_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – About Me &amp; Philosophy</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_about}
    <main>
        <header>
            <div class="header-title">
                <h2>About the Studio &amp; Lead Artist</h2>
                <p>A decade of capturing form, geometry, and human emotion across four continents</p>
            </div>
        </header>

        <div style="display:grid; grid-template-columns: 320px 1fr; gap:32px; align-items:start;">
            <div class="content-card" style="padding:0; overflow:hidden;">
                <img src="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d" alt="Artist Portrait" style="width:100%; height:360px; object-fit:cover;" />
                <div style="padding:20px;">
                    <h3 style="font-size:18px;">Julian Vance</h3>
                    <p style="color:var(--accent); font-size:12px; font-weight:700;">Creative Director &amp; Lead Photographer</p>
                </div>
            </div>

            <div>
                <div class="content-card">
                    <h3 style="font-size:18px; margin-bottom:12px;">The Creative Philosophy</h3>
                    <p style="color:var(--text-muted); line-height:1.7; font-size:14px; margin-bottom:14px;">
                        Photography is not merely the act of documentation; it is an act of reduction. Stripping away the extraneous noise of the modern world to expose pure form, emotion, and architectural tension.
                    </p>
                    <p style="color:var(--text-muted); line-height:1.7; font-size:14px;">
                        Working with both high-resolution digital medium format systems and classic black-and-white analog films, our studio delivers visuals that endure far beyond fleeting social media cycles.
                    </p>
                </div>

                <div class="content-card">
                    <h3 style="font-size:18px; margin-bottom:14px;">Select Exhibitions &amp; Honors</h3>
                    <ul style="list-style:none; display:flex; flex-direction:column; gap:10px; font-size:13px; color:var(--text-muted);">
                        <li>🏆 <strong>2025 International Photography Awards</strong> – 1st Place Fine Art Architecture</li>
                        <li>🏛️ <strong>Tokyo Metropolitan Museum of Photography</strong> – Solo Exhibition "Silence"</li>
                        <li>📰 <strong>Features:</strong> Wallpaper* Magazine, Architectural Digest, British Vogue, Monocle</li>
                    </ul>
                </div>
            </div>
        </div>
    </main>
</body>
</html>"""

    portfolio_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Visual Gallery Archive</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_portfolio}
    <main>
        <header>
            <div class="header-title">
                <h2>Complete Visual Gallery Archive</h2>
                <p>Filter by genre: Editorial, Architecture, Commercial Campaigns, and Fine Art</p>
            </div>
        </header>

        <div style="display:flex; gap:10px; margin-bottom:24px; flex-wrap:wrap;">
            <button class="btn btn-primary" onclick="filterGallery('All', this)">All Works</button>
            <button class="btn btn-outline" onclick="filterGallery('Editorial', this)">Editorial</button>
            <button class="btn btn-outline" onclick="filterGallery('Architecture', this)">Architecture</button>
            <button class="btn btn-outline" onclick="filterGallery('Commercial', this)">Commercial</button>
            <button class="btn btn-outline" onclick="filterGallery('Fine Art', this)">Fine Art</button>
        </div>

        <div class="gallery-grid" id="portfolioGrid">
            <div class="gallery-item" data-cat="Editorial">
                <img class="gallery-img" src="https://images.unsplash.com/photo-1534528741775-53994a69daeb" alt="Vogue Editorial" />
                <div class="gallery-body"><div class="gallery-cat">Editorial</div><div class="gallery-title">Echoes of Kyoto</div><div class="gallery-desc">Kyoto silk collection for Vogue.</div></div>
            </div>
            <div class="gallery-item" data-cat="Architecture">
                <img class="gallery-img" src="https://images.unsplash.com/photo-1513694203232-719a280e022f" alt="Architecture" />
                <div class="gallery-body"><div class="gallery-cat">Architecture</div><div class="gallery-title">Monolith in the Pines</div><div class="gallery-desc">Brutalist concrete architectural study.</div></div>
            </div>
            <div class="gallery-item" data-cat="Fine Art">
                <img class="gallery-img" src="https://images.unsplash.com/photo-1509198397868-475647b2a1e5" alt="Fine Art" />
                <div class="gallery-body"><div class="gallery-cat">Fine Art</div><div class="gallery-title">Shadows &amp; Solitude</div><div class="gallery-desc">Limited edition silver gelatin series.</div></div>
            </div>
            <div class="gallery-item" data-cat="Commercial">
                <img class="gallery-img" src="https://images.unsplash.com/photo-1524805444758-089113d48a6d" alt="Commercial Watch" />
                <div class="gallery-body"><div class="gallery-cat">Commercial</div><div class="gallery-title">Titan Chronograph</div><div class="gallery-desc">Global launch campaign for Swiss horology house.</div></div>
            </div>
        </div>
    </main>
    <script>
        function filterGallery(cat, btn) {{
            document.querySelectorAll('header ~ div button').forEach(b => b.className = 'btn btn-outline');
            btn.className = 'btn btn-primary';
            document.querySelectorAll('.gallery-item').forEach(item => {{
                if (cat === 'All' || item.getAttribute('data-cat') === cat) {{
                    item.style.display = 'block';
                }} else {{
                    item.style.display = 'none';
                }}
            }});
        }}
    </script>
</body>
</html>"""

    services_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Commission Packages</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_services}
    <main>
        <header>
            <div class="header-title">
                <h2>Services &amp; Commission Packages</h2>
                <p>Comprehensive creative direction, full-day on-location production, and licensing</p>
            </div>
            <div>
                <a href="contact.html" class="btn btn-primary">Request Commission Quote &rarr;</a>
            </div>
        </header>

        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap:24px;">
            <div class="content-card">
                <div style="font-size:12px; font-weight:700; color:var(--accent); text-transform:uppercase; margin-bottom:8px;">Editorial Package</div>
                <h3 style="font-size:24px; font-weight:800; margin-bottom:12px;">$3,500 <span style="font-size:13px; font-weight:400; color:var(--text-muted);">/ day</span></h3>
                <p style="color:var(--text-muted); font-size:13px; line-height:1.5; margin-bottom:16px;">Full day shoot, styling coordination, 20 master-retouched color and B&amp;W plates, print editorial licensing.</p>
                <a href="contact.html" class="btn btn-outline" style="width:100%; justify-content:center;">Select Package</a>
            </div>

            <div class="content-card" style="border-color:var(--primary);">
                <div style="font-size:12px; font-weight:700; color:var(--primary); text-transform:uppercase; margin-bottom:8px;">Commercial Campaign (Most Popular)</div>
                <h3 style="font-size:24px; font-weight:800; margin-bottom:12px;">$7,500 <span style="font-size:13px; font-weight:400; color:var(--text-muted);">/ 2-day production</span></h3>
                <p style="color:var(--text-muted); font-size:13px; line-height:1.5; margin-bottom:16px;">Multi-location production, creative direction, 50 campaign assets, international digital &amp; billboard usage rights.</p>
                <a href="contact.html" class="btn btn-primary" style="width:100%; justify-content:center;">Select Package</a>
            </div>

            <div class="content-card">
                <div style="font-size:12px; font-weight:700; color:var(--accent); text-transform:uppercase; margin-bottom:8px;">Architectural Monograph</div>
                <h3 style="font-size:24px; font-weight:800; margin-bottom:12px;">$4,800 <span style="font-size:13px; font-weight:400; color:var(--text-muted);">/ project</span></h3>
                <p style="color:var(--text-muted); font-size:13px; line-height:1.5; margin-bottom:16px;">Dawn-to-dusk exterior &amp; interior capture, aerial drone cinematography, custom hardcover portfolio book.</p>
                <a href="contact.html" class="btn btn-outline" style="width:100%; justify-content:center;">Select Package</a>
            </div>
        </div>
    </main>
</body>
</html>"""

    contact_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Contact &amp; Booking</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_contact}
    <main>
        <header>
            <div class="header-title">
                <h2>Direct Studio Inquiries &amp; Bookings</h2>
                <p>We review every brief carefully and respond within 24 business hours</p>
            </div>
        </header>

        <div style="display:grid; grid-template-columns: 1fr 340px; gap:32px; align-items:start;">
            <div class="content-card">
                <h3 style="margin-bottom:16px;">Commission Inquiry Form</h3>
                <form id="contactForm" onsubmit="event.preventDefault(); submitInquiry();" style="display:flex; flex-direction:column; gap:16px;">
                    <div>
                        <label style="display:block; font-size:12px; margin-bottom:6px; font-weight:600;">Full Name</label>
                        <input id="inqName" required value="Elena Rostova" style="width:100%; padding:10px 14px; border-radius:8px; background:#000; border:1px solid var(--border); color:#fff;" />
                    </div>
                    <div>
                        <label style="display:block; font-size:12px; margin-bottom:6px; font-weight:600;">Work Email</label>
                        <input id="inqEmail" type="email" required value="elena@vogue.com" style="width:100%; padding:10px 14px; border-radius:8px; background:#000; border:1px solid var(--border); color:#fff;" />
                    </div>
                    <div>
                        <label style="display:block; font-size:12px; margin-bottom:6px; font-weight:600;">Project Scope</label>
                        <select id="inqType" style="width:100%; padding:10px 14px; border-radius:8px; background:#000; border:1px solid var(--border); color:#fff;">
                            <option>Editorial &amp; Lookbook</option>
                            <option>Commercial Brand Campaign</option>
                            <option>Architectural Monograph</option>
                            <option>Fine Art Private Commission</option>
                        </select>
                    </div>
                    <div>
                        <label style="display:block; font-size:12px; margin-bottom:6px; font-weight:600;">Estimated Production Budget</label>
                        <select id="inqBudget" style="width:100%; padding:10px 14px; border-radius:8px; background:#000; border:1px solid var(--border); color:#fff;">
                            <option>$3,000 – $5,000</option>
                            <option>$5,000 – $10,000</option>
                            <option>$10,000 – $25,000</option>
                            <option>$25,000+</option>
                        </select>
                    </div>
                    <div>
                        <label style="display:block; font-size:12px; margin-bottom:6px; font-weight:600;">Creative Brief &amp; Timeline</label>
                        <textarea id="inqMsg" rows="4" style="width:100%; padding:10px 14px; border-radius:8px; background:#000; border:1px solid var(--border); color:#fff; resize:none;">We would love to commission your studio for our upcoming Autumn 2026 collection campaign in Tokyo.</textarea>
                    </div>
                    <button type="submit" class="btn btn-primary" style="justify-content:center; padding:12px;">Send Studio Inquiry &rarr;</button>
                </form>
            </div>

            <div class="content-card">
                <h3 style="font-size:16px; margin-bottom:14px;">Direct Representation</h3>
                <p style="font-size:13px; color:var(--text-muted); line-height:1.6; margin-bottom:14px;">
                    <strong>Global Management:</strong><br/>
                    studio@{title.lower().replace(' ', '')}.com<br/>
                    +1 (212) 849-2041
                </p>
                <p style="font-size:13px; color:var(--text-muted); line-height:1.6;">
                    <strong>Studios:</strong><br/>
                    📍 142 Mercer Street, New York NY<br/>
                    📍 3-12-8 Minami-Aoyama, Minato-ku, Tokyo
                </p>
            </div>
        </div>
    </main>
    <script>
        function submitInquiry() {{
            const name = document.getElementById('inqName').value;
            const email = document.getElementById('inqEmail').value;
            const type = document.getElementById('inqType').value;
            const budget = document.getElementById('inqBudget').value;
            const msg = document.getElementById('inqMsg').value;

            // Submit to /api/contact if available, otherwise local confirmation
            fetch('/api/contact', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{ name, email, project_type: type, budget, message: msg }})
            }}).catch(() => {{}}).finally(() => {{
                alert(`✨ Thank you, ${{name}}! Your commission inquiry for "${{type}}" has been received. Our studio will contact you within 24 hours.`);
                document.getElementById('contactForm').reset();
            }});
        }}
    </script>
</body>
</html>"""

    return {
        "src/static/styles.css": get_portfolio_css(),
        "src/static/index.html": index_html,
        "src/static/about.html": about_html,
        "src/static/portfolio.html": portfolio_html,
        "src/static/services.html": services_html,
        "src/static/contact.html": contact_html,
    }
