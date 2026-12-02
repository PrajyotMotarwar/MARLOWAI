"""Intelligent Domain & Website Architecture Classifier for Marlow AI.

Classifies project requirements into:
1. Website Architecture Mode: 'static' (multi-page static showcase/landing) vs 'dynamic' (full-stack API + database + UI)
2. Domain Archetype:
   - 'cherish_finance': Luxury finance & business analytics platform
   - 'ecommerce': Modern retail e-commerce store with cart & checkout
   - 'student_portal': Academic management, courses, grades & attendance
   - 'portfolio_static': Creative agency & photographer multi-page portfolio
   - 'landing_static': SaaS marketing landing page with pricing calculator
   - 'healthcare_clinic': Clinical appointment booking & patient directory
   - 'saas_dashboard': Subscription analytics & task productivity suite
   - 'custom_static': Tailored multi-page static site for arbitrary prompts
   - 'custom_dynamic': Tailored full-stack dynamic app for arbitrary prompts
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class ProjectIntent:
    domain: str
    mode: str  # "static" or "dynamic"
    title: str
    tagline: str
    primary_entity: str
    color_palette: Dict[str, str] = field(default_factory=dict)
    pages: List[Tuple[str, str, str]] = field(default_factory=list)  # (filename, icon, label)
    keywords: List[str] = field(default_factory=list)


def classify_project_intent(
    project_name: str,
    requirements_prompt: str,
    project_type: Optional[str] = None,
) -> ProjectIntent:
    """Analyze project name, requirements prompt, and project type to determine exact architecture."""
    text = f"{project_name} {requirements_prompt}".lower()
    proj_type_lower = (project_type or "").lower()

    # 1. Determine Mode: Static vs Dynamic
    # Explicit static cues
    is_explicit_static = (
        "static website" in proj_type_lower
        or "static site" in proj_type_lower
        or any(k in text for k in (
            "static website", "static site", "static landing", "static portfolio",
            "make static", "build static", "only static", "pure static", "html/css only"
        ))
    )
    # Explicit dynamic cues
    is_explicit_dynamic = (
        "full-stack" in proj_type_lower
        or "rest api" in proj_type_lower
        or any(k in text for k in (
            "dynamic website", "dynamic app", "full-stack", "full stack",
            "rest api", "fastapi backend", "crud", "database", "sqlite",
            "backend and frontend", "server actions", "api routes"
        ))
    )

    # 2. Check Domain Archetypes
    # A. Cherish Finance & Analytics
    if any(k in text for k in ("cherish", "the cherish & co", "operating surplus", "vendor spending", "expense management", "profit and loss")):
        return ProjectIntent(
            domain="cherish_finance",
            mode="dynamic",
            title=project_name or "The Cherish & Co",
            tagline="Luxury Business Finance & Sales Analytics Platform",
            primary_entity="Expense",
            color_palette={
                "primary": "#C86D7E",
                "accent": "#C5A059",
                "bg": "#FAF7F5",
                "card": "#FFFFFF",
                "text": "#2B2627",
            },
            pages=[
                ("index.html", "📊", "Dashboard"),
                ("expenses.html", "💸", "Expenses"),
                ("sales.html", "📈", "Sales"),
                ("analytics.html", "📉", "Analytics"),
                ("vendors.html", "🏢", "Vendors"),
                ("reports.html", "📑", "Reports"),
                ("settings.html", "⚙️", "Settings"),
                ("login.html", "🔒", "Sign In"),
            ],
        )

    # B. E-Commerce & Retail Stores
    if any(k in text for k in ("ecommerce", "e-commerce", "shopping", "store", "product catalog", "cart", "checkout", "sneaker", "clothing store", "retail")):
        mode = "static" if (is_explicit_static and not is_explicit_dynamic) else "dynamic"
        return ProjectIntent(
            domain="ecommerce",
            mode=mode,
            title=project_name or "ShopCraft Modern Store",
            tagline="Curated Retail & Digital Commerce Storefront",
            primary_entity="Product",
            color_palette={
                "primary": "#4F46E5",
                "accent": "#06B6D4",
                "bg": "#0F172A",
                "card": "#1E293B",
                "text": "#F8FAFC",
            },
            pages=[
                ("index.html", "🛍️", "Storefront"),
                ("products.html", "📦", "Catalog"),
                ("cart.html", "🛒", "Cart"),
                ("orders.html", "🚚", "My Orders"),
                ("admin.html", "📊", "Inventory"),
            ],
        )

    # C. Student Management & University Portal
    if any(k in text for k in ("student", "school", "university", "college", "course", "grade", "attendance", "transcript", "academic", "examination")):
        mode = "static" if (is_explicit_static and not is_explicit_dynamic) else "dynamic"
        return ProjectIntent(
            domain="student_portal",
            mode=mode,
            title=project_name or "EduPulse Academic Portal",
            tagline="Student Information, Courses, Attendance & Transcripts",
            primary_entity="Student",
            color_palette={
                "primary": "#0284C7",
                "accent": "#10B981",
                "bg": "#F8FAFC",
                "card": "#FFFFFF",
                "text": "#0F172A",
            },
            pages=[
                ("index.html", "🎓", "Dashboard"),
                ("students.html", "👥", "Students"),
                ("courses.html", "📚", "Courses"),
                ("attendance.html", "📅", "Attendance"),
                ("grades.html", "📝", "Grades"),
            ],
        )

    # D. Healthcare & Medical Clinic
    if any(k in text for k in ("doctor", "hospital", "clinic", "patient", "medical", "appointment", "healthcare", "medicine", "prescription")):
        mode = "static" if (is_explicit_static and not is_explicit_dynamic) else "dynamic"
        return ProjectIntent(
            domain="healthcare_clinic",
            mode=mode,
            title=project_name or "MediCare Clinical Platform",
            tagline="Appointments, Doctor Scheduling & Patient Health Records",
            primary_entity="Appointment",
            color_palette={
                "primary": "#0D9488",
                "accent": "#0284C7",
                "bg": "#F0FDFA",
                "card": "#FFFFFF",
                "text": "#134E4A",
            },
            pages=[
                ("index.html", "🏥", "Overview"),
                ("appointments.html", "🗓️", "Appointments"),
                ("doctors.html", "🩺", "Doctors"),
                ("patients.html", "📋", "Patients"),
                ("services.html", "💉", "Services"),
            ],
        )

    # E. Creative Portfolio / Freelancer / Photography (Default Static)
    if any(k in text for k in ("portfolio", "photographer", "photography", "designer", "artist", "agency", "creative", "freelance", "showcase", "resume")):
        mode = "dynamic" if is_explicit_dynamic else "static"
        return ProjectIntent(
            domain="portfolio_static" if mode == "static" else "custom_dynamic",
            mode=mode,
            title=project_name or "Aura Creative Studio",
            tagline="Selected Works, Visual Direction & Commission Inquiries",
            primary_entity="Project",
            color_palette={
                "primary": "#F43F5E",
                "accent": "#8B5CF6",
                "bg": "#09090B",
                "card": "#18181B",
                "text": "#FAFAFA",
            },
            pages=[
                ("index.html", "✨", "Featured"),
                ("about.html", "👤", "About Me"),
                ("portfolio.html", "🎨", "Gallery"),
                ("services.html", "💼", "Services"),
                ("contact.html", "✉️", "Contact"),
            ],
        )

    # F. SaaS Marketing Landing Page
    if any(k in text for k in ("landing page", "saas landing", "marketing site", "product landing", "startup landing", "pricing page")):
        mode = "dynamic" if is_explicit_dynamic else "static"
        return ProjectIntent(
            domain="landing_static" if mode == "static" else "saas_dashboard",
            mode=mode,
            title=project_name or "Nexus SaaS Engine",
            tagline="Next-Generation Developer Platform & Workflow Automation",
            primary_entity="Feature",
            color_palette={
                "primary": "#6366F1",
                "accent": "#EC4899",
                "bg": "#0B0F19",
                "card": "#111827",
                "text": "#F9FAFB",
            },
            pages=[
                ("index.html", "🚀", "Home"),
                ("features.html", "⚡", "Features"),
                ("pricing.html", "💳", "Pricing"),
                ("testimonials.html", "💬", "Reviews"),
                ("contact.html", "📞", "Get Demo"),
            ],
        )

    # G. SaaS Dashboard & Productivity Application
    if any(k in text for k in ("saas", "dashboard", "task", "project management", "kanban", "productivity", "analytics")):
        mode = "static" if (is_explicit_static and not is_explicit_dynamic) else "dynamic"
        return ProjectIntent(
            domain="saas_dashboard",
            mode=mode,
            title=project_name or "OmniFlow Cloud Platform",
            tagline="Enterprise Operations, Task Automation & Real-Time Metrics",
            primary_entity="Task",
            color_palette={
                "primary": "#3B82F6",
                "accent": "#10B981",
                "bg": "#0F172A",
                "card": "#1E293B",
                "text": "#F8FAFC",
            },
            pages=[
                ("index.html", "📊", "Overview"),
                ("tasks.html", "✅", "Task Board"),
                ("analytics.html", "📈", "Analytics"),
                ("team.html", "👥", "Team"),
                ("settings.html", "⚙️", "Settings"),
            ],
        )

    # H. Custom Universal fallback (Static or Dynamic based on cues)
    default_mode = "static" if is_explicit_static else "dynamic"
    title = project_name.strip() or "Universal Application"
    tagline = f"Tailored {default_mode.capitalize()} Platform for {title}"

    return ProjectIntent(
        domain="custom_static" if default_mode == "static" else "custom_dynamic",
        mode=default_mode,
        title=title,
        tagline=tagline,
        primary_entity="Item",
        color_palette={
            "primary": "#2563EB",
            "accent": "#059669",
            "bg": "#F8FAFC" if default_mode == "static" else "#0F172A",
            "card": "#FFFFFF" if default_mode == "static" else "#1E293B",
            "text": "#0F172A" if default_mode == "static" else "#F8FAFC",
        },
        pages=[
            ("index.html", "🏠", "Overview"),
            ("items.html", "📦", "Management"),
            ("analytics.html", "📊", "Analytics"),
            ("settings.html", "⚙️", "Settings"),
        ],
    )


def detect_project_domain(
    project_name: str,
    requirements_prompt: str,
    project_type: Optional[str] = None,
) -> str:
    """Return canonical domain identifier string (retains backward compatibility)."""
    intent = classify_project_intent(project_name, requirements_prompt, project_type)
    return intent.domain
