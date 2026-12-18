"""Otonom Otopark web uygulaması (Flask). Sorumlu: Burhan

Çalıştırma:  python app.py   ->  http://127.0.0.1:5000
"""
from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, jsonify

from .servis import IslemHatasi, OtoparkServisi


def create_app(ayar: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "gelistirme-anahtari-degistir"),
        ADMIN_USER=os.environ.get("ADMIN_USER", "admin"),
        ADMIN_PASS=os.environ.get("ADMIN_PASS", "otopark123"),
        DB_YOLU=os.environ.get("DB_YOLU", str(Path(__file__).resolve().parent.parent / "otopark.db")),
    )
    if ayar:
        app.config.update(ayar)

    # Bütün sayfalar aynı servis nesnesini (aynı otoparkı) kullanır
    app.extensions["servis"] = OtoparkServisi(app.config["DB_YOLU"])

    from .routes import auth, cikis, giris, musteri, panel, rapor
    for modul in (auth, panel, giris, cikis, rapor, musteri):
        app.register_blueprint(modul.bp)

    @app.errorhandler(IslemHatasi)
    def islem_hatasi(hata):
        # Beklenen hatalar (dolu yer, yanlış plaka...) kullanıcıya düzgün mesaj olarak gider
        return jsonify(hata=str(hata)), 400

    return app
