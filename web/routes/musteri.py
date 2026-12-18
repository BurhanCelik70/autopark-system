"""Herkese açık müşteri sayfası: "Otoparkta yer var mı?" Sorumlu: Burhan

Bu sayfa için giriş gerekmez. Sürücü telefonundan bakıp boş yer olup
olmadığını, hangi katta yer olduğunu ve tarifeyi görür.
Gizlilik için plakalar ve araç bilgileri burada GÖSTERİLMEZ.
"""
from __future__ import annotations

from flask import Blueprint, jsonify, render_template

from . import servis

bp = Blueprint("musteri", __name__)


@bp.route("/musait")
def sayfa():
    return render_template("musait.html")


@bp.route("/api/musait")
def musait():
    return jsonify(servis().musaitlik())
