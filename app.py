import os
import uuid

from flask import (Flask, render_template, request, redirect,
                   url_for, abort)
from markupsafe import Markup
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB photo limit

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED = {"jpg", "jpeg", "png", "webp"}

# Clean line icons (used when an ad has no photo)
ICON_PATHS = {
    "Mobiles": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
    "Vehicles": '<path d="M3 13l2-6a2 2 0 0 1 2-1h10a2 2 0 0 1 2 1l2 6v4a1 1 0 0 1-1 1h-1a2 2 0 0 1-4 0H9a2 2 0 0 1-4 0H4a1 1 0 0 1-1-1z"/><path d="M3 13h18"/>',
    "Property": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    "Electronics": '<rect x="4" y="5" width="16" height="11" rx="1"/><path d="M2 19h20"/>',
    "Furniture": '<path d="M5 11V8a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v3"/><path d="M3 13a2 2 0 0 1 4 0v2h10v-2a2 2 0 0 1 4 0v4H3z"/><path d="M5 17v2M19 17v2"/>',
    "Fashion": '<path d="M8 3L3 6l2 4 3-1v11h8V9l3 1 2-4-5-3a4 4 0 0 1-8 0z"/>',
    "Books": '<path d="M4 19.5V5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19.5A2 2 0 0 1 6 17.5h13"/>',    
}
CATEGORIES = list(ICON_PATHS.keys())

# Demo ads are kept in memory for now. SQLite comes next.
# Optional photos: put a file with the given name in static/images/
ads = [
    {"id": 1, "title": "iPhone 12 (128GB)", "price": 85000, "city": "Lahore",
     "category": "Mobiles", "phone": "0300-1234567", "image": "images/iphone-12.jpg",
     "description": "Excellent condition. Original box and charger included."},
    {"id": 2, "title": "Study Table with 2 Drawers", "price": 6000, "city": "Karachi",
     "category": "Furniture", "phone": "0311-7654321", "image": "images/study-table.jpg",
     "description": "Solid wood table with two drawers. Slightly used."},
    {"id": 3, "title": "Honda Civic 2016", "price": 3800000, "city": "Islamabad",
     "category": "Vehicles", "phone": "0321-1112233", "image": "images/honda-civic.jpg",
     "description": "First owner, original paint, complete documents."},
    {"id": 4, "title": "Samsung Galaxy A54 (8/128)", "price": 62000, "city": "Faisalabad",
     "category": "Mobiles", "phone": "0333-2223344", "image": "images/galaxy-a54.jpg",
     "description": "PTA approved, 10/10 condition, with warranty card."},
    {"id": 5, "title": "Dell Latitude 7490, Core i5 8th Gen", "price": 58000, "city": "Lahore",
     "category": "Electronics", "phone": "0300-5556677", "image": "images/dell-laptop.jpg",
     "description": "8GB RAM, 256GB SSD, 14-inch display. Battery backup 4 hours."},
    {"id": 6, "title": "3-Seater Sofa Set", "price": 45000, "city": "Rawalpindi",
     "category": "Furniture", "phone": "0345-8889900", "image": "images/sofa-set.jpg",
     "description": "5-seater set (3+1+1) in grey fabric. Used for one year."},
    {"id": 7, "title": "5 Marla Plot, Bahria Town", "price": 6500000, "city": "Rawalpindi",
     "category": "Property", "phone": "0312-4445566", "image": "images/plot.jpg",
     "description": "Corner plot, possession available, all dues cleared."},
    {"id": 8, "title": "Men's Leather Jacket (L)", "price": 7500, "city": "Karachi",
     "category": "Fashion", "phone": "0301-7778899", "image": "images/jacket.jpg",
     "description": "Genuine leather, size large. Worn only a few times."},
    {"id": 9, "title": "Suzuki Alto 2019", "price": 2650000, "city": "Karachi",
     "category": "Vehicles", "phone": "0322-3334455", "image": "images/suzuki-alto.jpg",
     "description": "Low mileage, genuine condition, all documents up to date."},
     {"id": 10, "title": "Forty Rules of Love", "price": 2500, "city": "Lahore",
     "category": "Books", "phone": "0300-9998877", "image": "images/rules-of-love.jpg",
     "description": "Complete set for first and second year. Clean pages, no markings."}, 
     {"id": 11, "title": "Atomic Habits", "price": 1200, "city": "Lahore",
     "category": "Books", "phone": "0300-1110001", "image": "images/atomic-habits.jpg",
     "description": "Self-improvement bestseller. Clean pages, no markings."},
    {"id": 12, "title": "The Psychology of Money", "price": 1100, "city": "Karachi",
     "category": "Books", "phone": "0311-1110002", "image": "images/psychology-of-money.jpg",
     "description": "Popular personal finance book in good condition."},
    {"id": 13, "title": "AI for Everyone", "price": 900, "city": "Islamabad",
     "category": "Books", "phone": "0321-1110003", "image": "images/ai-for-everyone.jpg",
     "description": "Beginner-friendly introduction to artificial intelligence."},
    {"id": 14, "title": "Artificial Intelligence", "price": 2200, "city": "Lahore",
     "category": "Books", "phone": "0333-1110004", "image": "images/artificial-intelligence.jpg",
     "description": "University textbook, useful for BS AI students."},
    {"id": 15, "title": "Fundamentals of New Artificial Intelligence", "price": 1800, "city": "Rawalpindi",
     "category": "Books", "phone": "0345-1110005", "image": "images/fundamentals-of-ai.jpg",
     "description": "Course book in good condition, lightly used."},
    {"id": 16, "title": "The Philosophy of Hegel", "price": 1500, "city": "Faisalabad",
     "category": "Books", "phone": "0312-1110006", "image": "images/hegel.jpg",
     "description": "Philosophy reading, clean copy."},
    {"id": 17, "title": "The Art of Laziness", "price": 800, "city": "Karachi",
     "category": "Books", "phone": "0301-1110007", "image": "images/art-of-laziness.jpg",
     "description": "Light and practical read. Like new."},
]


@app.template_filter("money")
def money(value):
    try:
        return f"Rs {int(value):,}"
    except (ValueError, TypeError):
        return f"Rs {value}"


@app.context_processor
def inject_globals():
    def icon(category, size=48):
        paths = ICON_PATHS.get(category, '<rect x="4" y="4" width="16" height="16" rx="2"/>')
        return Markup(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
        )

    def photo(ad):
        """URL of the ad photo, or None if there is no photo file."""
        rel = ad.get("image")
        if rel and os.path.exists(os.path.join(BASE_DIR, "static", rel)):
            return url_for("static", filename=rel)
        return None

    return {"icon": icon, "photo": photo, "categories": CATEGORIES}


@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    results = ads
    if q:
        ql = q.lower()
        results = [a for a in results
                   if ql in a["title"].lower()
                   or ql in a["description"].lower()
                   or ql in a["city"].lower()
                   or ql in a["category"].lower()]
    if category:
        results = [a for a in results if a["category"] == category]
    results = sorted(results, key=lambda a: a["id"], reverse=True)
    return render_template("index.html", ads=results, q=q, active=category)


@app.route("/ad/<int:ad_id>")
def detail(ad_id):
    ad = next((a for a in ads if a["id"] == ad_id), None)
    if ad is None:
        abort(404)
    return render_template("detail.html", ad=ad)


@app.route("/post", methods=["GET", "POST"])
def post():
    if request.method == "POST":
        image = None
        file = request.files.get("photo")
        if file and file.filename:
            ext = file.filename.rsplit(".", 1)[-1].lower()
            if ext in ALLOWED:
                name = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
                file.save(os.path.join(UPLOAD_DIR, name))
                image = f"uploads/{name}"
        ads.append({
            "id": max([a["id"] for a in ads], default=0) + 1,
            "title": request.form["title"].strip(),
            "price": request.form["price"],
            "city": request.form["city"].strip(),
            "category": request.form["category"],
            "phone": request.form["phone"].strip(),
            "description": request.form["description"].strip(),
            "image": image,
        })
        return redirect(url_for("home"))
    return render_template("post.html")


if __name__ == "__main__":
    app.run(debug=True)