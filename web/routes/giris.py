"""Araç girişi ve simülasyon. Sorumlu: Ege"""
from __future__ import annotations

from flask import Blueprint, jsonify, render_template

from . import giris_gerekli, json_govde, servis

bp = Blueprint("giris", __name__)


@bp.route("/arac-giris")
@giris_gerekli
def sayfa():
    return render_template("giris.html", aktif="giris")


@bp.route("/api/giris", methods=["POST"])
@giris_gerekli
def arac_giris():
    v = json_govde()
    return jsonify(servis().giris(v.get("plaka", ""), bool(v.get("abone"))))


@bp.route("/api/kuyruk/<path:plaka>", methods=["DELETE"])
@giris_gerekli
def siradan_cik(plaka):
    servis().siradan_cikar(plaka)
    return jsonify(ok=True)


@bp.route("/api/simule", methods=["POST"])
@giris_gerekli
def simule():
    v = json_govde()
    saat = v.get("saat")
    return jsonify(servis().simule_et(int(v.get("seed", 42)), int(saat) if saat not in (None, "") else None))
