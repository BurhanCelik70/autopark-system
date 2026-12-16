"""Raporlar ve yoğunluk analizi. Sorumlu: Muhammet"""
from __future__ import annotations

from datetime import date

from flask import Blueprint, Response, jsonify, render_template, request

from ..servis import IslemHatasi
from . import giris_gerekli, servis

bp = Blueprint("rapor", __name__)


def _gun() -> date:
    try:
        return date.fromisoformat(request.args.get("gun") or date.today().isoformat())
    except ValueError:
        raise IslemHatasi("Tarih YYYY-AA-GG biçiminde olmalı")


@bp.route("/raporlar")
@giris_gerekli
def sayfa():
    return render_template("rapor.html", aktif="rapor")


@bp.route("/api/rapor")
@giris_gerekli
def rapor():
    return jsonify(servis().rapor(_gun()))


@bp.route("/api/rapor/indir")
@giris_gerekli
def indir():
    """gunluk_rapor() metnini .txt dosyası olarak indirir."""
    gun = _gun()
    return Response(
        servis().rapor(gun)["metin"], mimetype="text/plain; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=otopark-rapor-{gun}.txt"},
    )
