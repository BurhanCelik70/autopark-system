"""Canlı otopark paneli. Sorumlu: Burhan"""
from __future__ import annotations

from flask import Blueprint, jsonify, render_template

from . import giris_gerekli, servis

bp = Blueprint("panel", __name__)


@bp.route("/")
@giris_gerekli
def sayfa():
    return render_template("panel.html", aktif="panel")


@bp.route("/api/durum")
@giris_gerekli
def durum():
    return jsonify(servis().durum())
