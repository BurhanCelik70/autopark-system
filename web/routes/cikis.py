"""Araç çıkışı, ödeme ve tarife ayarları. Sorumlu: Sudenaz"""
from __future__ import annotations

from flask import Blueprint, jsonify, render_template, request

from . import giris_gerekli, json_govde, servis

bp = Blueprint("cikis", __name__)


@bp.route("/cikis")
@giris_gerekli
def sayfa():
    return render_template("cikis.html", aktif="cikis")


@bp.route("/ayarlar")
@giris_gerekli
def ayarlar_sayfasi():
    return render_template("ayarlar.html", aktif="ayarlar")


@bp.route("/api/cikis/onizle", methods=["POST"])
@giris_gerekli
def onizle():
    return jsonify(servis().cikis_onizle(json_govde().get("plaka", "")))


@bp.route("/api/cikis", methods=["POST"])
@giris_gerekli
def cikis():
    v = json_govde()
    verilen = v.get("verilen")
    return jsonify(servis().cikis(
        v.get("plaka", ""), v.get("yontem", ""),
        verilen=float(verilen) if verilen not in (None, "") else None,
        kart_no=v.get("kart_no"),
    ))


@bp.route("/api/ayarlar", methods=["GET", "POST"])
@giris_gerekli
def ayarlar():
    if request.method == "POST":
        return jsonify(servis().ayarlari_guncelle(json_govde()))
    return jsonify(servis().ayarlar())
