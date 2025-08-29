from flask import Flask, request, redirect, url_for, flash, render_template
import os
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

app: Flask = Flask(__name__)

base_dir = os.path.abspath(os.path.dirname(__file__))

# load env
load_dotenv()

# konfigurasi secret key
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

#konfigurasi database
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(base_dir, 'latihan.db')}"
# matikan notifikasi sqlalchemy 
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# Instalasi database
db = SQLAlchemy(app)

# Membuat model table dengan OOP
class User(db.Model):
    id: int = db.Column(db.Integer, primary_key = True)
    username: str = db.Column(db.String(80), nullable=False, unique=True)
    email: str = db.Column(db.String(80), nullable=False, unique=True)

    # __repr__ adalah method yang digunakan untuk menampilkan representasi objek saat di print
    def __repr__(self):
        return f"<User {self.username}>"

@app.route("/")
def index():
    users = User.query.all()
    return render_template("home.html", users=users)

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        username: str = request.form['username']
        email: str = request.form['email']

        new_user = User(username= username, email=email)

        try:
            db.session.add(new_user)
            db.session.commit()
            flash("berhasil menambahkan data")
            return redirect(url_for("index"))
        except:
            db.session.rollback()
            flash("Gagal menambahkan data")
    
    return render_template("add.html")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    # dapatkan 1 user, kalau engga ada kasi 404
    user_to_update = User.query.get_or_404(id)

    if request.method == "POST":
        user_to_update.username = request.form['username']
        user_to_update.email = request.form['email']

        try:
            # kalau berhasil lakukan commit untuk merubah row di database
            db.session.commit()
            flash("Berhasil mengubah data")
            return redirect(url_for('index'))
        except:
            # kalau gagal, lakukan rollback supaya data di database tidak berubah
            db.session.rollback()
            flash("Gagal mengubah data")
    
    return render_template("edit.html", user = user_to_update)

@app.route("/delete/<int:id>", methods=["GET", "POST"])
def delete(id):
    user_to_delete = User.query.get_or_404(id)
    try:
        db.session.delete(user_to_delete)
        db.session.commit()
        flash("Data berhasil dihapus")
    except:
        db.session.rollback()
        flash("Data gagal dihapus")
    
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)