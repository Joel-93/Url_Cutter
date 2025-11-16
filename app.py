from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import string, random

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    long_url = db.Column(db.String(2000))
    short_id = db.Column(db.String(10), unique=True)

def generate_short_id(n=6):
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(n))

@app.route("/", methods=["GET"])
def home():
    short_url = None
    long_url = request.args.get("long_url")

    if long_url:
        short_id = generate_short_id()

        while URL.query.filter_by(short_id=short_id).first():
            short_id = generate_short_id()

        new_url = URL(long_url=long_url, short_id=short_id)
        db.session.add(new_url)
        db.session.commit()

        # IMPORTANT FOR KWS — must be /s/<id>.html
        short_url = url_for("redirect_short_url", short_id=short_id, _external=True)

    return render_template("index.html", short_url=short_url)

# KWS WORKING ROUTE
@app.route("/s/<short_id>.html")
def redirect_short_url(short_id):
    record = URL.query.filter_by(short_id=short_id).first_or_404()
    return redirect(record.long_url)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5020, debug=True)
