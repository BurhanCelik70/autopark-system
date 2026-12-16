"""Yönetici girişi. Sorumlu: Burhan"""
from __future__ import annotations

import hmac

from flask import Blueprint, current_app, redirect, render_template, request, session, url_for

bp = Blueprint("auth", __name__)


@bp.route("/giris", methods=["GET", "POST"])
def giris_yap():
    hata = None
    if request.method == "POST":
        kullanici = request.form.get("kullanici", "")
        sifre = request.form.get("sifre", "")
        # compare_digest: şifre karşılaştırmasında zamanlama saldırısını önler
        if (hmac.compare_digest(kullanici, current_app.config["ADMIN_USER"])
                and hmac.compare_digest(sifre, current_app.config["ADMIN_PASS"])):
            session["yonetici"] = kullanici
            sonraki = request.args.get("sonraki", "/")
            return redirect(sonraki if sonraki.startswith("/") and not sonraki.startswith("//") else "/")
        hata = "Kullanıcı adı veya şifre hatalı"
    return render_template("login.html", hata=hata)


@bp.route("/cikis-yap")
def cikis_yap():
    session.clear()
    return redirect(url_for("auth.giris_yap"))
